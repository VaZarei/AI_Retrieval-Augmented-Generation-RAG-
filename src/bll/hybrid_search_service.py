from llama_index.embeddings.google import GeminiEmbedding
from qdrant_client.http import models
# به جای from sentence_transformers import CrossEncoder
from sentence_transformers.cross_encoder import CrossEncoder
# حتما نصب باشد: pip install sentence-transformers
import numpy as np

from src.dal.qdrant_repository import QdrantRepository
from config.setting import Setting


class HybridSearchService(Setting):

    def __init__(self):
        self.embed_model = GeminiEmbedding(
            self.google_embed_model_name
        )

        self.repo = QdrantRepository()
        self.rerank_model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

    def search(self, query_text: str, user_dept: str, top_k: int = 5):
        initial_search_limit = 15  # کاندیداهای اولیه برای ریرنکر

        # ۱. تولید وکتور
        dense_vector = self.embed_model.get_query_embedding(query_text)

        # ۲. فیلتر امنیتی
        security_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="access_departments",
                    match=models.MatchAny(any=[str(user_dept)])
                )
            ]
        )

        # ۳. جستجو در Qdrant
        dense_result = self.repo.query_dense(
            dense_vector=dense_vector,
            security_filter=security_filter,
            top_k=initial_search_limit
        )

        keyword_result = self.repo.scroll_keyword(
            query_text=query_text,
            security_filter=security_filter,
            top_k=initial_search_limit
        )

        # --- بخش مفقود شده: شروع ادغام نتایج ---
        merged_candidates = {}

        # نتایج وکتوری
        for point in dense_result.points:
            merged_candidates[point.id] = {
                "payload": point.payload,
                "initial_score": point.score
            }

        # نتایج متنی (بدون تکرار)
        for point in keyword_result[0]:
            if point.id not in merged_candidates:
                merged_candidates[point.id] = {
                    "payload": point.payload,
                    "initial_score": 0.3
                }
        # --- پایان بخش ادغام ---

        # ۴. بررسی وجود کاندیداها
        if not merged_candidates:
            return []

        # ۵. فرآیند Re-ranking
        candidate_list = list(merged_candidates.values())
        pairs = [[query_text, c["payload"].get("text", "")] for c in candidate_list]
        
        # اجرای ریرنکر بدون پروگرس بار و با سرعت بیشتر
        rerank_scores = self.rerank_model.predict(
            pairs, 
            batch_size=32, 
            show_progress_bar=False
        )

        for i, score in enumerate(rerank_scores):
            candidate_list[i]["final_score"] = float(score)

        # ۶. مرتب‌سازی و خروجی
        sorted_result = sorted(candidate_list, key=lambda x: x["final_score"], reverse=True)
        return [item["payload"] for item in sorted_result[:top_k]]
from llama_index.embeddings.google import GeminiEmbedding
from qdrant_client.http import models

from src.dal.qdrant_repository import QdrantRepository
from config.setting import Setting


class HybridSearchService(Setting):

    def __init__(self):
        self.embed_model = GeminiEmbedding(self.google_embed_model_name)
        self.repo = QdrantRepository()
        self.collection_name = self.qdrant_collection_name

    def _build_security_filter(self, user_dept):

        return models.Filter(
            must=[
                models.FieldCondition(
                    key="access_departments",
                    match=models.MatchAny(any=[str(user_dept)])
                )
            ]
        )

    def _dense(self, query_text):
        return self.embed_model.get_query_embedding(query_text)

    def search(self, query_text, user_dept, top_k=5):

        dense_vector = self.embed_model.get_query_embedding(query_text)

        security_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="access_departments",
                    match=models.MatchAny(any=[str(user_dept)])
                )
            ]
        )

        # 1. Dense search (DAL)
        dense_result = self.repo.query_dense(
            dense_vector,
            security_filter,
            top_k
        )

        # 2. Keyword search (DAL)
        keyword_result = self.repo.scroll_keyword(
            query_text,
            security_filter,
            top_k
        )

        # 3. Merge (Hybrid logic)
        merged = {}

        for p in dense_result.points:
            merged[p.id] = p

        for p in keyword_result[0]:
            merged[p.id] = p

        return [p.payload for p in merged.values()][:top_k]
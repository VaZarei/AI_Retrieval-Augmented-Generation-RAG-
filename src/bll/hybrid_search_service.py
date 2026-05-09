from llama_index.embeddings.google import GeminiEmbedding
from qdrant_client.http import models

from src.dal.qdrant_repository import QdrantRepository
from config.setting import Setting


class HybridSearchService(Setting):

    def __init__(self):

        self.embed_model = GeminiEmbedding(
            self.google_embed_model_name
        )

        self.repo = QdrantRepository()

    def search(self,query_text: str, user_dept: str, top_k: int = 5):

        # ---------------------------------
        # 1. Query Embedding
        # ---------------------------------

        dense_vector = self.embed_model.get_query_embedding(query_text)

        # ---------------------------------
        # 2. Security Filter
        # ---------------------------------

        security_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="access_departments",
                    match=models.MatchAny(
                        any=[str(user_dept)]
                    )
                )
            ]
        )

        # ---------------------------------
        # 3. Dense Search
        # ---------------------------------

        dense_result = self.repo.query_dense(
            dense_vector=dense_vector,
            security_filter=security_filter,
            top_k=top_k
        )

        # ---------------------------------
        # 4. Keyword Search
        # ---------------------------------

        keyword_result = self.repo.scroll_keyword(
            query_text=query_text,
            security_filter=security_filter,
            top_k=top_k
        )
        
        # ---------------------------------
        # 5. Score Fusion
        # ---------------------------------

        merged = {}

        # Dense score weight
        for point in dense_result.points:

            merged[point.id] = {
                "payload": point.payload,
                "score": point.score * 0.7
            }

        # Keyword score weight
        for point in keyword_result[0]:

            keyword_score = 0.3

            if point.id in merged:

                merged[point.id]["score"] += keyword_score

            else:

                merged[point.id] = {
                    "payload": point.payload,
                    "score": keyword_score
                }
        
        # ---------------------------------
        # 6. Sort By Final Score
        # ---------------------------------

        sorted_result = sorted(merged.values(),key=lambda x: x["score"],reverse=True)
        
        # ---------------------------------
        # 7. Return Top K
        # ---------------------------------
        
        return [ item["payload"] for item in sorted_result[:top_k] ]
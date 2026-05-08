from llama_index.embeddings.google import GeminiEmbedding
from qdrant_client.http import models
from config.setting import Setting


class HybridSearchService(Setting):
    def __init__(self):
        self.client = self.qdrantclient
        self.collection_name = self.qdrant_collection_name
        self.embed_model = GeminiEmbedding(self.google_embed_model_name)

    def search(self, query_text, user_dept, top_k=5):

        query_vector = self.embed_model.get_query_embedding(query_text)

        security_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="access_departments",
                    match=models.MatchAny(any=[str(user_dept)])
                )
            ]
        )

        search_result = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            query_filter=security_filter
        )

        return [hit.payload for hit in search_result.points]
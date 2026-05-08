
from config.setting import Setting
from qdrant_client.http import models


class QdrantRepository(Setting):

    def __init__(self):
        self.client = self.qdrantclient
        self.collection_name = self.qdrant_collection_name

    def query(self, dense_vector, text_query, security_filter, top_k):
        
        print("dense_vector: ", dense_vector, 
              "text_query: ", text_query, 
              "security_filter: ", security_filter,
              "top_k: ", top_k , sep="|\n" , end="\n\n")
      
        return self.client.query_points(
            collection_name=self.collection_name,

            prefetch=[

                models.Prefetch(
                    query=dense_vector,
                    # using="dense",
                    limit=top_k * 2,
                    filter=security_filter
                ),

                models.Prefetch(
                    query=text_query,
                    using="text",
                    limit=top_k * 2,
                    filter=security_filter
                ),
            ],

            query=models.FusionQuery(
                fusion=models.Fusion.RRF
            ),

            limit=top_k
        )
    


    def scroll_keyword(self, query_text, security_filter, top_k):

        return self.client.scroll(
            collection_name=self.collection_name,

            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="text",
                        match=models.MatchText(text=query_text)
                    ),
                    security_filter.must[0]
                ]
            ),

            limit=top_k
        )
    
    def query_dense(self, dense_vector, security_filter, top_k):

        return self.client.query_points(
            collection_name=self.collection_name,
            query=dense_vector,
            query_filter=security_filter,
            limit=top_k * 2
        )
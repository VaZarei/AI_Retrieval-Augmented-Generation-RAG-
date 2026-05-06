import os
from llama_index.embeddings.google import GeminiEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
import qdrant_client


from config.setting import Setting
from src.dal.qdrant_get_or_create_collection import qdrant_get_or_create_collection





class TransferNodesToDb(Setting):
    def __init__(self):
        self.collection_name = Setting.qdrant_collection_name
        self.qdrant_collection_name = Setting.qdrant_collection_name
        self.qdrant_client = qdrant_client.QdrantClient(host=Setting.qdrant_host, port=Setting.qdrant_port)
        self.vector_size= Setting.google_vector_size
        self.indexing_threshold=Setting.qdrant_indexing_threshold

     
    def _node_to_embedding_vectorization(self, node_accumulator, collection_name):
        """
        Convering nodes to vector and put them in db
        """

        if not node_accumulator:
            print("No nodes to process.")
            return


        try:
           
            vector_store = QdrantVectorStore(
                client=self.qdrant_client, 
                collection_name=collection_name
            )

            print(f"Vectorizing {len(node_accumulator)} nodes via Gemini API...")

            
            
            embed_model = GeminiEmbedding(
            model_name=Setting.google_embed_model_name,
            api_key= Setting.api_key,
            embed_batch_size=Setting.google_embed_batch_size    
            )
            nodes_with_embeddings = embed_model(node_accumulator) # batch Nodes to send google on any request. 

            vector_store.add(nodes_with_embeddings) # sending Vectors to DB

            print(f"Successfully sent {len(nodes_with_embeddings)} vectorized nodes to Qdrant.")
            
        except Exception as e:
            print(f"Error in Vectorization/Ingestion: {e}")



    def conversion(self, node_accumulator) :
        qdrant_get_or_create_collection(client=self.qdrant_client,
                                         collection_name =self.qdrant_collection_name,
                                         vector_size= self.vector_size, 
                                         indexing_threshold=self.indexing_threshold
                                         )
        
        self._node_to_embedding_vectorization(node_accumulator, self.qdrant_collection_name)

        print("\n\n------------------EnD of Vectorization----------------------")
        


        






















# --- نحوه فراخوانی در بدنه اصلی کد شما ---
# if len(node_accumulator) >= db_threshold:
#     process_and_send_to_qdrant(node_accumulator)
#     node_accumulator.clear()
import os
from llama_index.embeddings.google import GeminiEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
import qdrant_client


from config.setting import Setting
from src.dal.qdrant_collection_status import qdrant_collection_status

from aiolimiter import AsyncLimiter
import asyncio




class TransferNodesToDb(Setting):
    def __init__(self):
        self.collection_name = Setting.qdrant_collection_name
        self.qdrant_collection_name = Setting.qdrant_collection_name
        self.qdrant_client = Setting.qdrantclient
        
        self.vector_store=QdrantVectorStore(
            client=self.qdrant_client,
            collection_name=self.collection_name
            )
        
        self.embed_model = GeminiEmbedding(
            model_name=Setting.google_embed_model_name,
            api_key=Setting.api_key,
            embed_batch_size=Setting.google_embed_batch_size
        )
        
        self.vector_size= Setting.google_vector_size
        self.indexing_threshold=Setting.qdrant_indexing_threshold
        self.rate_limiter = AsyncLimiter(9, 1)

     
    async def _node_to_embedding_vectorization(self, node_accumulator):

        if not node_accumulator:
            print("No nodes to process.")
            return

        try:
            print(f"Vectorizing {len(node_accumulator)} nodes via Gemini API...")

            async with self.rate_limiter:

                # Extract texts from nodes
                texts = [node.text for node in node_accumulator]
         
                # Generate embeddings
                embeddings = await asyncio.to_thread(
                    self.embed_model.get_text_embedding_batch,
                    texts
                )

                # Attach embeddings to nodes
                for node, embedding in zip(node_accumulator, embeddings):
                    node.embedding = embedding

                # Store in Qdrant
                await asyncio.to_thread(
                    self.vector_store.add,
                    node_accumulator
                )
            
            
            
            
            # async with self.rate_limiter:

            #     nodes_with_embeddings = await asyncio.to_thread(
            #         self.embed_model,
            #         node_accumulator
            #     )

            #     await asyncio.to_thread(
            #         self.vector_store.add,
            #         nodes_with_embeddings
            #     )
            

                print(
                    f"Successfully sent {len(node_accumulator)} "
                    f"vectorized nodes to Qdrant."
                )

        except Exception as e:
            print(f"Error in Embedding / Vectorization: {e}")



    def conversion(self, node_accumulator):

        qdrant_collection_status()

        asyncio.run(
            self._node_to_embedding_vectorization(node_accumulator)
        )

        print("\n\n------------------EnD of Vectorization----------------------")
        


        






















# unit_test
# if len(node_accumulator) >= db_threshold:
#     process_and_send_to_qdrant(node_accumulator)
#     node_accumulator.clear()
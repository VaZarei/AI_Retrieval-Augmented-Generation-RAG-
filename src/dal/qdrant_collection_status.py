from qdrant_client.http import models
import qdrant_client
from config.setting import Setting


def qdrant_collection_status():
    """Checking if the collection exists or not"""
    client = Setting.qdrantclient
    collection_name = Setting.qdrant_collection_name
    vector_size = Setting.qdrant_vector_size
    indexing_threshold = Setting.qdrant_indexing_threshold 
    
    try:
        collections = client.get_collections().collections
        exists = any(c.name == collection_name for c in collections)

        if not exists:
            print(f"There's no collection. Creating {collection_name} ...")

            client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                ),
                optimizers_config=models.OptimizersConfigDiff(
                    indexing_threshold=indexing_threshold,
                ),
            )

            print(f"Collection '{collection_name}' created successfully.")

        else:
            print(f"Collection '{collection_name}' already exists.")

    except Exception as e:
        print(f"Error during collection management: {e}")


# # Test_Unit
# client = qdrant_client.QdrantClient(
#     host=Setting.qdrant_host,
#     port=Setting.qdrant_port
# )

# COLLECTION_NAME = "oil_docs_v1"

# qdrant_get_or_create_collection(client, COLLECTION_NAME, vector_size=384, indexing_threshold=Setting.qdrant_indexing_threshold)
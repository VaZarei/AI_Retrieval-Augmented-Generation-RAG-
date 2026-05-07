from dotenv import load_dotenv
import os
from google import genai
import qdrant_client

load_dotenv()



class Setting:
    
    #App
    config_path = "config/departments.json"

    #AI
    provider = "gemini"
    api_key = os.getenv("GOOGLE_API_KEY")
    google_client = genai.Client(api_key = api_key)

    llm_model = "gemini-2.5-flash-lite"
    google_embed_model_name="models/gemini-embedding-001" # set vectorsize to 768
    google_vector_size = 3072
    google_embed_batch_size=100
    


    # Performance Config
      # def proces_single_file:
    chunk_size=512 
    chunk_overlap=50

    # db
    # Redis
    redis_host='redis'
    redis_port=6379
    redis_db=0
    redis_persist_path = "./backups/bloom_filter_storage.bin"
    redis_capacity = 1000000
    redis_error_rate = float(0.0001)
    

    # Qdrant
    qdrant_host="qdrant"
    qdrant_port=6333
    qdrant_indexing_threshold = 10000
    qdrant_collection_name = "oil_docs_collection_v1"
    qdrant_vector_size = google_vector_size

    qdrantclient = qdrant_client.QdrantClient(host=qdrant_host, port=qdrant_port)











# class Setting:
#     api_key = "XYZ"
#     llm_model = "gemini"


# class Child(Setting):

#     @classmethod
#     def show_config(cls):
#         print(cls.api_key)
#         print(cls.llm_model)

 
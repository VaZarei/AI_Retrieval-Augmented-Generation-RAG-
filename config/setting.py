from dotenv import load_dotenv
import os
from google import genai


load_dotenv()



class Setting:
    
    #App
    config_path = "config/departments.json"

    #AI
    provider = "gemini"
    api_key = os.getenv("GOOGLE_API_KEY")
    llm_model = "gemini-2.5-flash-lite"
    google_client = genai.Client(api_key = api_key)


    # Redis
    bloom_filter_storage = "./data/bloom_filter_storage.bin"








# class Setting:
#     api_key = "XYZ"
#     llm_model = "gemini"


# class Child(Setting):

#     @classmethod
#     def show_config(cls):
#         print(cls.api_key)
#         print(cls.llm_model)

 
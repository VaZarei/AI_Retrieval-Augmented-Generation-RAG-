from config.setting import Setting
from src.dal.config_repository import ConfigRepository
from src.dal.redis_client import RedisStateClient
from src.bll.scanner_service import IngestionOrchestrator
from src.bll.hash_bloom_process import HashBloomCheck
from src.bll.models import FileOutputSchema
from src.bll.description_service import DescriptionService
from src.bll.node_maker import Node_maker


from llama_index.core import SimpleDirectoryReader
from llama_index.readers.file import PyMuPDFReader


def main():
    
  
    config_repo = ConfigRepository(Setting.config_path)
    redis_client = RedisStateClient()
    
   
    orchestrator = IngestionOrchestrator(config_repo, redis_client)
    description_maker = DescriptionService()

    
    
    file_count = 0
    for file_payload in orchestrator.stream_new_files():
        obj = FileOutputSchema(**file_payload)
        # --------------------------------------------------------------------------
        # print("file_payload: ", type(file_payload))



        # print("file payload type : ", type(file_payload))
        # print(file_payload)
        instance = Node_maker(orchestrator.stream_new_files())
        instance.node()
        




































        # hash_bloom_instance = HashBloomCheck(Setting.bloom_filter_storage)
        # if not hash_bloom_instance.bloom_check(file_payload['path']):

        #     answer = description_maker.file_description(file_payload['path'])
        #     print("description: ", answer)
           
       
        
      
        


   



















        # ----------------------------------------------------------------------------   
        file_count += 1
        # print(f"📄 [{file_count:03}] NEW FILE DETECTED")
        # print(f"    - Dept: {file_payload['name']} ({file_payload['dept_id']})")
        # print(f"    - Path: {file_payload['path']}")
        # print(f"    - Modified: {file_payload['last_modified']}")
        # print(f"    - Prompt: {file_payload['custom_prompt'][:50]}...")
        # print("-" * 40)

    
        

if __name__ == "__main__":
    main()
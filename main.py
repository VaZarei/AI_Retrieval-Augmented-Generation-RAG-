import time
import logging

from config.setting import Setting
from src.dal.config_repository import ConfigRepository
from src.dal.redis_client import RedisStateClient
from src.bll.scanner_service import IngestionOrchestrator
from src.bll.hash_bloom_process import HashBloomCheck
from src.bll.models import FileOutputSchema
from src.bll.description_service import DescriptionService
from src.bll.node_maker import NodeMaker

from llama_index.core import SimpleDirectoryReader
from llama_index.readers.file import PyMuPDFReader

from engin.single_chat_engin import SingleChatEngine
from engin.intract_chat_engin import InteractChatEngine
from engin.selection_type_chat import SelectionTypeChat


logging.basicConfig(level=logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("qdrant_client").setLevel(logging.WARNING)
# logging.basicConfig(level=logging.ERROR)

def main():
    start = time.perf_counter()

    redis_client = RedisStateClient()
    config_repo = ConfigRepository(Setting.config_path)
    orchestrator = IngestionOrchestrator(config_repo, redis_client)
    instance = NodeMaker(orchestrator.stream_new_files())
    instance.node()



    end = time.perf_counter()
    runtime_= end-start
    print(f"Processed Time : {runtime_}")
    with open("log_time.txt" , "w") as f:
        f.write(f"Time: {runtime_}")
        





   

    

        
    
if __name__ == "__main__":
    start = time.perf_counter()
    main()


    # to single ask:
    # instance = SingleChatEngine()
    # instance.single_ask(user_dept="IT")

    # to Inractive Chat:
    # instance = InteractChatEngine()
    # instance.interact_chat(user_dept="IT")

    instance = SelectionTypeChat()
    instance.chat_type('interactive', user_dept='IT')   # single / interactive









    end = time.perf_counter()
    runtime_= end-start
    print(f"Processed Time : {runtime_}")
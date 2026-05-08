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
import time
from engin.chat_engine import OilCompanyChatEngine
import logging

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

        # ۱. ساخت موتور چت (فقط یک‌بار در ابتدای برنامه)
    engine = OilCompanyChatEngine()

    # ۲. هر جا لازم بود فقط بپرسید
    # user_query = "any location mentioned in the documents? "
    user_query = " any document with : Vahid, if yes  what's it about? "
    user_department = "IT"

    result = engine.ask(user_query, user_department)

    print(f"Answer: {result}")
    # print(f"📍 Sources: {result['sources']}") 






    end = time.perf_counter()
    runtime_= end-start
    print(f"Processed Time : {runtime_}")
import sys
import os
from src.dal.config_repository import ConfigRepository
from src.dal.redis_client import RedisStateClient
from src.bll.scanner_service import IngestionOrchestrator
from src.bll.hash_bloom_process import HashBloomCheck
# اضافه کردن مسیر جاری به PYTHONPATH برای شناسایی پکیج src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))





def main():
    """
    نقطه ورود اصلی سیستم RAG برای شرکت نفت.
    این لایه (Presentation Layer) مسئولیتی در قبال منطق اسکن ندارد 
    و فقط خروجی غنی‌شده را مصرف می‌کند.
    """
    
    # ۱. تنظیمات اولیه لایه‌های داده
    # مسیر فایل جی‌سون دپارتمان‌ها
    CONFIG_PATH = "config/departments.json"
    
  
    config_repo = ConfigRepository(CONFIG_PATH)
    redis_client = RedisStateClient()
    
    # ۲. ایجاد ارکستراتور (لایه منطق تجاری)
    orchestrator = IngestionOrchestrator(config_repo, redis_client)

    
    file_count = 0
    for file_payload in orchestrator.stream_new_files():
        # ----------------------------------------------------------------------------   
        hash_bloom_instance = HashBloomCheck("./data/bloom_filter_storage.bin")
        if not hash_bloom_instance.bloom_check(file_payload['path']):

            print(f"{file_count} : this file is not in bloom_filter : {file_payload['path']}")
            # print(file_payload['description'])
       
            
      
        


   



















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
import os
from config.setting import Setting
from pybloom_live import BloomFilter

class BloomStateService(Setting):
    def __init__(self, persist_path=Setting.redis_persist_path, capacity =Setting.redis_capacity, error_rate = Setting.redis_error_rate):
        self.persist_path = persist_path
        self.capacity = capacity
        self.error_rate = error_rate

        
       
        os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
      

        if os.path.exists(self.persist_path):
            try:
                with open(self.persist_path, 'rb') as f:
                    self.bf = BloomFilter.fromfile(f)
      
            except Exception as e:
                self.bf = BloomFilter(capacity=self.capacity, error_rate=self.error_rate)
        else:
            # make a bloom filter in the cache
            self.bf = BloomFilter(capacity=self.capacity, error_rate=self.error_rate)

    def is_already_processed(self, file_hash: str) -> bool:
        return file_hash in self.bf

    def add_hash(self, file_hash: str):
        self.bf.add(file_hash)
        # ذخیره آنی بعد از هر اضافه کردن (یا می‌توانید در انتهای پردازش کلی صدا بزنید)
        self.save_to_disk()
        print(f"{file_hash} added to storage.")

    def save_to_disk(self):
        with open(self.persist_path, 'wb') as f:
            self.bf.tofile(f)





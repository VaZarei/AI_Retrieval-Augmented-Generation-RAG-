import time
from datetime import datetime
from typing import Optional

# فرض می‌کنیم کتابخانه redis نصب است: pip install redis
try:
    import redis
except ImportError:
    print("Error: Please install redis library using 'pip install redis'")
    exit()

class StateManager:
    def __init__(self, host='redis', port=6379, db=0):
        # اتصال به دیتابیس ردیس
        self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
        self.last_scan_key = "scanner:last_scan_time"
        self.processed_files_key = "scanner:processed_files"

    def get_last_scan_time(self):
        return self.client.get(self.last_scan_key)

    def set_last_scan_time(self):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.client.set(self.last_scan_key, now)
        return now

    def is_file_processed(self, file_path):
        # بررسی وجود عضو در مجموعه (Set) ردیس - سرعت O(1)
        return self.client.sismember(self.processed_files_key, file_path)

    def mark_file_as_processed(self, file_path):
        # اضافه کردن به مجموعه
        self.client.sadd(self.processed_files_key, file_path)

# --- اجرای آزمایشی (Standalone Test) ---

def run_demo():
    # ۱. اتصال (فرض بر این است که ردیس روی لوکال هاست بالا است)
    try:
        db = StateManager()
        db.client.ping() # تست اتصال
    except Exception as e:
        print(f"Redis not found! Error: {e}")
        return



import time

# فرض کن این کلاس StateManager است که بالاتر نوشتیم
# db = StateManager() 

def demo_bloom():
    db = StateManager()
    
    # فایل‌هایی که اسکنر پیدا کرده است
    discovered_files = [
        "/app/data/report_v1.pdf",
        "/app/data/invoice_99.pdf",
        "/app/data/new_research.pdf"
    ]

    print("--- FIRST SCAN ---")
    for file in discovered_files:
        # ۱. چک می‌کنیم آیا قبلاً در بلوم ثبت شده؟
        if db.is_file_processed(file):
            print(f"[SKIP] {file} already in Bloom Filter.")
        else:
            print(f"[PROCESS] Doing heavy work on: {file}...")
            time.sleep(0.5) # شبیه سازی پردازش
            
            # ۲. بعد از پردازش، در بلوم ثبتش می‌کنیم
            db.mark_file_as_processed(file)
            print(f"[DONE] Registered in Bloom.")

    print("\n--- SECOND SCAN (Immediately After) ---")
    # دوباره همان فایل‌ها را چک می‌کنیم
    for file in discovered_files:
        if db.is_file_processed(file):
            print(f"[WHITELIST] {file} detected by Bloom Filter. No reprocessing needed.")
        else:
            print(f"[ERROR] This shouldn't happen!")

if __name__ == "__main__":
    demo_bloom()







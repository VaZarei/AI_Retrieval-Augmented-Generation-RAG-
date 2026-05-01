import queue
import threading
from typing import Generator, Dict, Any, List
from src.utils.file_scanner import FileScanner  # مطمئن شو مسیر ایمپورت درست است

class IngestionOrchestrator:
    def __init__(self, config_repo, redis_client):
        self.config_repo = config_repo
        self.redis_client = redis_client
        self.result_queue = queue.Queue(maxsize=10000)
        
        # سیستم گزارش‌دهی متمرکز
        self.global_stats = {
            "total_scanned": 0,
            "total_accepted": 0,
            "ignored_by_extension": {},
            "ignored_by_date": 0
        }
        self._stats_lock = threading.Lock()

    def _process_department(self, dept: Dict[str, Any]):
        dept_id = dept['dept_id']
        # خواندن تری‌شولد از ردیس (فقط خواندنی)
        threshold_time = self.redis_client.get_threshold(dept_id)
        
        # مقداردهی اسکنر با پسوندهای مجاز دپارتمان
        scanner = FileScanner(target_extensions=dept['target_extensions'])
        
        for folder in dept['folders']:
            # فراخوانی متد اسکن از کلاسی که اول فرستادی
            for file_info in scanner.scan(folder, threshold_time=threshold_time):
                
                with self._stats_lock:
                    self.global_stats["total_scanned"] += 1
                    
                    # فیلتر ۱: بررسی پسوند
                    if not file_info['is_match']:
                        ext = file_info['extension']
                        self.global_stats["ignored_by_extension"][ext] = \
                            self.global_stats["ignored_by_extension"].get(ext, 0) + 1
                        continue

                    # فیلتر ۲: بررسی تاریخ ویرایش
                    if not file_info['is_new']:
                        self.global_stats["ignored_by_date"] += 1
                        continue

                    # تایید نهایی برای مرحله بعد
                    self.global_stats["total_accepted"] += 1
                
                # غنی‌سازی متادیتا
                enriched_data = {
                    **file_info,
                    "dept_id": dept_id,
                    "name": dept['name'],
                    "custom_prompt": dept.get('custom_prompt', "")
                }
                self.result_queue.put(enriched_data)

    def stream_new_files(self) -> Generator[Dict[str, Any], None, None]:
        """
        متد اصلی برای شروع عملیات اسکن موازی و برگرداندن نتایج به صورت Generator.
        """
        departments = self.config_repo.get_departments_config()
        threads = []

        # استارت تردها برای هر دپارتمان
        for dept in departments:
            t = threading.Thread(target=self._process_department, args=(dept,))
            t.start()
            threads.append(t)

        # مصرف کردن صف و Yield به Main
        while any(t.is_alive() for t in threads) or not self.result_queue.empty():
            try:
                # تایم‌اوت کوتاه برای چک کردن وضعیت Alive بودن تردها
                yield self.result_queue.get(timeout=0.1)
            except queue.Empty:
                continue

        # اطمینان از پایان تمام تردها
        for t in threads:
            t.join()
            
        # چاپ گزارش نهایی پس از پایان کار
        self._print_final_report()

    def _print_final_report(self):
        # print("\n" + "="*50)
        # print("📊 FINAL INGESTION REPORT")
        # print(f"🔹 Total Files Encountered:  {self.global_stats['total_scanned']}")
        # print(f"✅ Total Files Sent to RAG: {self.global_stats['total_accepted']}")
        # print(f"⏳ Files Skipped (Old):      {self.global_stats['ignored_by_date']}")
        # print(f"🚫 Extension Mismatches:     {sum(self.global_stats['ignored_by_extension'].values())}")
        # if self.global_stats['ignored_by_extension']:
        #     print(f"   Details: {dict(sorted(self.global_stats['ignored_by_extension'].items(), key=lambda x: x[1], reverse=True)[:5])}...")
        # print("="*50)
        pass
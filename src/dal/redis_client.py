import redis

class RedisStateClient:
    def __init__(self, host='redis', port=6379, db=0):
        # اتصال به ردیس با قابلیت decode_responses برای دریافت استرینگ
        self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)

    def get_threshold(self, dept_id: str) -> str:
        """فقط خواندن تاریخ از ردیس - بدون تغییر در مقدار آن"""
        threshold = self.client.get(f"scan:threshold:{dept_id}")
        return threshold if threshold else "1970-01-01 00:00:00"
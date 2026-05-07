from config.setting import Setting
import redis

class RedisStateClient(Setting):
    def __init__(self):
        self.host = self.redis_host
        self.port = self.redis_port
        self.db = self.redis_db
       
        self.client = redis.Redis(host=self.host, port=self.port, db=self.db, decode_responses=True)

    def get_threshold(self, dept_id: str) -> str:
  
        threshold = self.client.get(f"scan:threshold:{dept_id}")
        return threshold if threshold else "1970-01-01 00:00:00"
from qdrant_client import QdrantClient
from qdrant_client.http import models
from config.setting import Setting


class QdrantManager(Setting):
    def __init__(self):
        self.client = QdrantClient(host=self.qdrant_host, port=self.qdrant_port)
        self.collection = self.qdrant_collection_name

    def prepare_for_hybrid(self):
        """فعال‌سازی قابلیت جستجو روی متن‌های فارسی و انگلیسی"""
        self.client.create_payload_index(
            collection_name=self.collection,
            field_name="text", 
            field_schema=models.TextIndexParams(
                type="text",
                tokenizer=models.TokenizerType.MULTILINGUAL, # بسیار مهم برای متن‌های فارسی/انگلیسی شما
                lowercase=True,
                cleans_text=True
            )
        )
        # همچنین برای فیلتر امنیتی سریع، روی دپارتمان هم ایندکس می‌سازیم
        self.client.create_payload_index(
            collection_name=self.collection,
            field_name="access_departments",
            field_schema=models.PayloadSchemaType.KEYWORD
        )
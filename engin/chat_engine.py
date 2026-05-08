import os
from src.dal.sqdrant_client import QdrantManager
from src.bll.hybrid_search_service import HybridSearchService
from engin.rag_chain import RagEngine
from config.setting import Setting

class OilCompanyChatEngine(Setting):
    def __init__(self):
        # ۱. تنظیمات اولیه ثابت
        self.collection_name = self.qdrant_collection_name
        self.gemini_api_key = self.api_key
        # self.host = self.qdrant_host
        # self.port = self.qdrant_port

        
        # ۲. راه‌اندازی زیرساخت‌ها (یک‌بار برای همیشه)
        self.q_manager = QdrantManager()
        
        # ۳. اینستنس گرفتن از سرویس‌های داخلی
        self.search_service = HybridSearchService()
        self.rag_engine = RagEngine(api_key=self.gemini_api_key)
        
        # print(f"✅ Chat Engine initialized for collection: {self.collection_name}")

    def ask(self, query: str, user_dept: str, top_k: int = 4):
        """
        تنها فانکشنی که از بیرون صدا می‌زنید.
        ورودی: سوال کاربر و دپارتمان او
        خروجی: پاسخ نهایی + منابع (Sources)
        """
        try:
            # گام اول: جستجوی هوشمند
            relevant_chunks = self.search_service.search(
                query_text=query, 
                user_dept=user_dept, 
                top_k=top_k
            )

            if not relevant_chunks:
                return {
                    "answer": "becuase of security you have not access to the answer.",
                    "sources": []
                }

            # گام دوم: تولید پاسخ با LLM
            answer = self.rag_engine.generate_answer(query=query, contexts=relevant_chunks)

            # گام سوم: خروجی ساختاریافته
            return {
                "answer": answer,
                "sources": [
                    {"name": c['name'], "path": c['path'], "chunk": c['chunk_id']} 
                    for c in relevant_chunks
                ]
            }

        except Exception as e:
            return {"answer": f"Error in processing : {str(e)}", "sources": []}
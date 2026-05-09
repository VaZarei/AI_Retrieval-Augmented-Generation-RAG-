from src.bll.hybrid_search_service import HybridSearchService
from engin.rag_engin import RagEngine
from config.setting import Setting



class OilCompanyChatEngine(Setting):

    def __init__(self):

        self.search_service = HybridSearchService()
        self.rag_engine = RagEngine()

    def ask(
            self,
            query,
            user_dept,
            chat_history=None
    ):

        contexts = self.search_service.search(
            query_text=query,
            user_dept=user_dept
        )

        if not contexts:
            return "No access or no data found"

        return self.rag_engine.generate_answer(
            query=query,
            contexts=contexts,
            chat_history=chat_history or []
        )
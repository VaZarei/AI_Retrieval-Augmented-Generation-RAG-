from src.bll.hybrid_search_service import HybridSearchService
from engin.single_rag_engin import SingleRagEngine
from config.setting import Setting



class SingleChatEngine(Setting):
    def __init__(self):
        self.search_service = HybridSearchService()
        self.rag_engine = SingleRagEngine()

    def ask(self, query, user_dept):

        contexts = self.search_service.search(
            query_text=query,
            user_dept=user_dept
        )

        if not contexts:
            return "No access or no data found"

        return self.rag_engine.generate_answer(query, contexts)
    

    def single_ask(self, user_dept):
        print("Hi, I am ready for single question.\n\n")
        query = input("Question: ")

        return(print(self.ask(query, user_dept)))


        
    










    """ goes to main.py for mono realation no Memory
    
        engine = OilCompanyChatEngine()

    # ۲. هر جا لازم بود فقط بپرسید
    # user_query = "any location mentioned in the documents? "
    user_query = "integrated circuit"
    user_department = "IT"

    result = engine.ask(user_query, user_department)

    print(f"Answer: {result}")
    """
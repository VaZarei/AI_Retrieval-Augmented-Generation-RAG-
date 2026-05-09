from src.bll.hybrid_search_service import HybridSearchService
from engin.interact_rag_engin import InteractRagEngine
from config.setting import Setting



class InteractChatEngine(Setting):

    def __init__(self):

        self.search_service = HybridSearchService()
        self.rag_engine = InteractRagEngine()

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
    
    def interact_chat(self,user_dept):
        print("Hi, I am ready for a interactive chat.\n\n")

        chat_history = []

        while True:

            user_query = input("\nYou: ")

            if user_query.lower() in ["exit", "quit"]:
                break

            answer = self.ask(
                query=user_query,
                user_dept=user_dept,
                chat_history=chat_history
            )

            print(f"\nAssistant: {answer}")

            # save memory
            chat_history.append({
                "user": user_query,
                "assistant": answer
            })


    







# from engin.intract_chat_engin import InteractChatEngine


# def interact_chat():

#     engine = InteractChatEngine()

#     user_department = "IT"

#     chat_history = []

#     while True:

#         user_query = input("\nYou: ")

#         if user_query.lower() in ["exit", "quit"]:
#             break

#         answer = engine.ask(
#             query=user_query,
#             user_dept=user_department,
#             chat_history=chat_history
#         )

#         print(f"\nAssistant: {answer}")

#         # save memory
#         chat_history.append({
#             "user": user_query,
#             "assistant": answer
#         })
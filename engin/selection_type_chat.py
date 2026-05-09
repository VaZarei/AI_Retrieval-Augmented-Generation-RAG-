from engin.single_chat_engin import SingleChatEngine
from engin.intract_chat_engin import InteractChatEngine

class SelectionTypeChat:
    def __init__(self):
        self.ins_single_ask = SingleChatEngine()
        self.ins_interactive_chat = InteractChatEngine()


    def chat_type(self,type, user_dept):
        match type:
            case "single" : 
                self.ins_single_ask.single_ask(user_dept)
            case "interactive" :
                self.ins_interactive_chat.interact_chat(user_dept)

            case _:
                print("type is not match")
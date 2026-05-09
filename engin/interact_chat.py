

from engin.chat_engine import OilCompanyChatEngine


def interact_chat():

    engine = OilCompanyChatEngine()

    user_department = "IT"

    chat_history = []

    while True:

        user_query = input("\nYou: ")

        if user_query.lower() in ["exit", "quit"]:
            break

        answer = engine.ask(
            query=user_query,
            user_dept=user_department,
            chat_history=chat_history
        )

        print(f"\nAssistant: {answer}")

        # save memory
        chat_history.append({
            "user": user_query,
            "assistant": answer
        })



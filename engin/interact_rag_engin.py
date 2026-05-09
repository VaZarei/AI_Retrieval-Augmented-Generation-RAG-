import google.generativeai as genai
from config.setting import Setting



import google.generativeai as genai

from config.setting import Setting


class InteractRagEngine(Setting):

    def __init__(self):

        genai.configure(api_key=self.api_key)

        self.model = genai.GenerativeModel(
            self.llm_model
        )

    def generate_answer(
            self,
            query,
            contexts,
            chat_history
    ):

        # -------------------------
        # Context
        # -------------------------

        texts = []

        for c in contexts:

            if "text" in c:
                texts.append(c["text"])

        combined_context = "\n\n---\n\n".join(texts)

        # -------------------------
        # Conversation Memory
        # -------------------------

        memory = []

        for item in chat_history[-5:]:

            memory.append(
                f"User: {item['user']}"
            )

            memory.append(
                f"Assistant: {item['assistant']}"
            )

        conversation_history = "\n".join(memory)

        # -------------------------
        # Prompt
        # -------------------------

        prompt = f"""
                You are an expert assistant at the Oil Company.
                and you are going to help employees to find their question among documents.

                Rules:
                
                - full passage and knowledge in second line.
                - Keep continuity with previous conversation.
                - If answer does not exist in context say: "these are close to the answer: 'provide the close answer'."

                
                Conversation History:
                {conversation_history}

                Context:
                {combined_context}

                Current User Question:
                {query}
                """

        response = self.model.generate_content(
            prompt
        )

        return response.text
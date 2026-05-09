import google.generativeai as genai
from config.setting import Setting
import json


class RagEngine(Setting):

    def __init__(self):
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.llm_model)

    def generate_answer(self, query, contexts):

        texts = []

        for c in contexts:

            # اگر text مستقیم نبود
            if "text" in c:
                texts.append(c["text"])

            # # (LlamaIndex)
            # elif "_node_content" in c:
            #     node = json.loads(c["_node_content"])
            #     texts.append(node.get("text", ""))

        combined_context = "\n\n---\n\n".join(texts)
        

        prompt = f"""
        You are an expert assistant at the Oil Company.
        Answer only based on context.

        Context:
        {combined_context}

        Question:
        {query}
        """
        # print("\n\nprompt: ", prompt)
        response = self.model.generate_content(prompt)
        return response.text
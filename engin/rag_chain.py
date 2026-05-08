import google.generativeai as genai
import json
from config.setting import Setting

class RagEngine(Setting):
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(self.llm_model)
        

    def generate_answer(self, query, contexts):

        # استخراج متن واقعی از _node_content
        combined_context = "\n\n---\n\n".join([json.loads(c["_node_content"])["text"] for c in contexts])

        # print("combined_context: ", combined_context)

        prompt = f"""
        find the answer in the context :
        
        Context:
        {combined_context}
        
        User Question: {query}
        
        Answer (English Language):
        """

        response = self.model.generate_content(prompt)
        return response.text
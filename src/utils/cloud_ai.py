from config.setting import Setting
import time



class CloudAILLM(Setting):
        
    def _gemini_llm(self, prompt):
        response = self.google_client.models.generate_content(
            model= self.llm_model,
            contents=prompt
        )
        return response.text
    
    def create_answer(self, prompt):
        if self.provider in ("GEMINI", "gemini", "Gemini"):

            try:
                answer = self._gemini_llm(prompt)
            except Exception as e:
                print(f"First try to catch answer of llm is refused because:\n{e}")
                try:
                    answer = self._gemini_llm(prompt)
                except:
                    time.sleep(2)
                    print("Second try to catch answer of llm is refused - so the answer is None")
                    answer = None

            return answer
        else:
            print(f"The dedicated provider: {self.provider} has not been defined already.")
    


        
# test:
# instance = CloudAILLM()

# try:
#    print(instance.create_answer("what day is it today ?"))
# except:
#     print("the model is not available")
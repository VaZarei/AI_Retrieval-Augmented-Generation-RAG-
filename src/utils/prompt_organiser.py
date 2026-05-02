class PromptOrganiser:
    def __init__(self):
          pass
        


    def _text_file_description_prompt(self):
            
            eng_prompt = """You are generating metadata for vector search.

                            Task:
                            Checking what is the document usage for example a contract or resume or reciept or etc in less than 5 words and Summarize the following text into a short, search-optimized description.

                            Rules:
                            - Max 30 words
                            - Use clear, factual language
                            - Include key entities, topics, and intent
                            - Avoid filler words
                            - No explanation
                            - Return ONLY the answer. No extra text.
                            Output format:
                            "answer"

                            Text:
                        """
            return eng_prompt
    

    def _spreadsheet_file_description_prompt(self):
            
            eng_prompt = """You are generating metadata for vector search.

                            Task:
                            Analyze the spreadsheet structure and determine the business purpose of the file (for example: payroll report, invoice tracking, employee records, procurement orders, security logs, financial summary, etc.) in less than 5 words.
                            Then generate a short, search-optimized semantic description for retrieval systems.

                            Rules:
                            - Max 30 words
                            - Use clear, factual language
                            - Include important business entities, topics, departments, or data categories
                            - Focus on searchable semantic meaning
                            - Avoid filler words
                            - Do NOT mention formatting or spreadsheet structure
                            - Do NOT explain your reasoning
                            - Return ONLY the answer. No extra text.

                            Output format:
                            "answer"

                            Spreadsheet Metadata:
                        """
            return eng_prompt
    

    def eng_prompt(self, file_type:str):
         match file_type.lower():
               case "text_files":
                    return self._text_file_description_prompt()
               case "spreadsheets":
                     return self._spreadsheet_file_description_prompt()
               case _:
                     return ""
                     
         



         



   
   
# instance = PromptService("description")

# print(instance.eng_prompt())
                  


        
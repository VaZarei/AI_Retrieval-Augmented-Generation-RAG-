from config.setting import Setting
from src.utils.cloud_ai import CloudAILLM
from src.utils.prompt_organiser import PromptOrganiser



class DescriptionService:
    def __init__(self):
        self.cloud_instance = CloudAILLM()
        self.PromptOrganiser_instance = PromptOrganiser()



    def file_description(self, path):
        file_format = self._detect_file_format(path)
        match file_format:
            case 'txt'| 'doc'|'docx' :
                return self.text_file_description(path)
                
            case 'pdf':
                print(f"this format still has not been processd: {file_format}")
                return ""
            
            case 'xls'| 'csv'| 'xlsx':
                print(f"this format still has not been processd: {file_format}")
                return ""
                
            case _:
                print(f"this format still has not been processd: {file_format}")
                return ""
                
    

    def text_file_description(self, path):
        with open(path, 'r', encoding="utf-8") as f:
            chunk = f.read(1000)

            eng_prompt= self.PromptOrganiser_instance.eng_prompt("text_files")
            description = self.cloud_instance.create_answer(eng_prompt + chunk)

        return description
    


    def _detect_file_format(self, path:str):
        suffix=path.split('.')[-1]
        return suffix.lower()




# #Unit test:
# instance = DescriptionService()

# answer = instance.file_description("../bank/it/text.txt")

# print(answer)

# print(instance._detect_file_format("../bank/it/text.txt"))
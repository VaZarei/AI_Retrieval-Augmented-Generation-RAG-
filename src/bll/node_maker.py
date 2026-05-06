from src.utils.get_batches import get_batches
from src.utils.process_single_file import process_single_file
from concurrent.futures import ProcessPoolExecutor

class Node_maker:
    def __init__(self, payload):
        self.payload = payload
        self.node_threshold = 10000 # about 100MB of Ram
        self.batches = get_batches(self.payload , batch_size=1000)
        

    def node(self):
        print("self.batches: " , self.batches)
        node_accumulator = []
        for batch in (self.batches):
            
            print("\n\n\n\nbatch: " , batch , sep="\n"+"-"*30, end="*"*50)
            # print(batch['path'])
            
         
          
            # print("88888888888888888888888888888888888: ", batch)
            with ProcessPoolExecutor(max_workers=2) as executor:
                results = executor.map(process_single_file, batch)
                # print("\n\nresualt: ", results)
                for file_nodes in results:
                    if file_nodes :
                    
                        node_accumulator.extend(file_nodes)
                        

            
                    if len(node_accumulator) >= self.node_threshold:
                        text1 = """node_accumulator.clear()
                                  processed_in_this_batch.clear() # خالی کردن لیست فایلهای ثبت شده """
                        print("text1: " , text1)
                        node_accumulator.clear()

                if node_accumulator:
                    text2= """send_to_vector_db(node_accumulator)
                    update_bloom_and_save(processed_in_this_batch)
                    node_accumulator.clear()
                    processed_in_this_batch.clear()"""

                    print("text2: " , text2)
                    node_accumulator.clear()





           



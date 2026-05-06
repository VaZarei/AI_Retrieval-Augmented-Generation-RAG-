from src.utils.get_batches import get_batches
# from src.utils.process_single_file import process_single_file
from concurrent.futures import ProcessPoolExecutor
from .transfer_nodes_to_db import TransferNodesToDb
from src.utils.file_enrichment import FileEnrichment


class Node_maker:
    def __init__(self, payload):
        self.payload = payload
        self.node_threshold = 10 # about 100MB of Ram
        self.batches = get_batches(self.payload , batch_size=1000)
        self.instance_TransferNodesToDb = TransferNodesToDb()
        self.instance_FileEnrichment = FileEnrichment()
        

    def node(self):
       
        node_accumulator = []
        for batch in (self.batches):
            
            with ProcessPoolExecutor(max_workers=2) as executor:
                results = executor.map(self.instance_FileEnrichment.process_single_file, batch)
                
                for file_nodes in results:
                    if file_nodes :
                       
                        node_accumulator.extend(file_nodes)
                        

            
                    if len(node_accumulator) >= self.node_threshold:
                        print("node_accumulator: ", len(node_accumulator))
                        self.instance_TransferNodesToDb.conversion(node_accumulator)

                        text1= """
                        update_bloom_and_save(processed_in_this_batch)
                        node_accumulator.clear()
                        processed_in_this_batch.clear()"""

                        print("text1: " , text1)
                        node_accumulator.clear()
                        

                if node_accumulator:
                    print("node_accumulator: ", len(node_accumulator))
                    self.instance_TransferNodesToDb.conversion(node_accumulator)

                    text2= """send_to_vector_db(node_accumulator)
                    update_bloom_and_save(processed_in_this_batch)
                    node_accumulator.clear()
                    processed_in_this_batch.clear()"""

                    print("text2: " , text2)
                    node_accumulator.clear()





           



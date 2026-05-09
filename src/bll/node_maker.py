from src.utils.get_batches import get_batches
from concurrent.futures import ProcessPoolExecutor
from .transfer_nodes_to_db import TransferNodesToDb
from src.utils.file_enrichment import FileEnrichment
import os

class NodeMaker:
    def __init__(self, payload):
        self.payload = payload
        self.node_threshold = 2000
        self.instance_TransferNodesToDb = TransferNodesToDb()
        
    def node(self):
        node_accumulator = []
       
        file_batches = get_batches(self.payload, batch_size=100)
        enrichment_service = FileEnrichment()

        with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
            for batch in file_batches:
                
                results = executor.map(enrichment_service.process_single_file, batch)
                
                for file_nodes in results:
                    if file_nodes:
                        # print(file_nodes.__doc__
                        node_accumulator.extend(file_nodes)
                        
                    
                        if len(node_accumulator) >= self.node_threshold:
                            print(f"Threshold reached ({len(node_accumulator)} nodes). Sending to DB...")
                            self.instance_TransferNodesToDb.conversion(node_accumulator)
                            node_accumulator.clear()

        
        if node_accumulator:
            print(f"Sending final {len(node_accumulator)} nodes to DB...")
            self.instance_TransferNodesToDb.conversion(node_accumulator)
            node_accumulator.clear()
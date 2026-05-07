from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
import os
from src.bll.models import FileMetaDataBV
from src.utils.hash_util import calculate_file_hash
from src.bll.description_service import DescriptionService
from src.dal.bloom_service import BloomStateService
from concurrent.futures import ThreadPoolExecutor



class FileEnrichment:
    """
    FileEnrichment is responsible for transforming raw file inputs into structured,
    added Description for the file and enriched nodes ready for vectorization and storage in a vector database and register the file's content as a hash code in the Bloom Filter.

    Core Responsibilities:
    ----------------------
    1. Content Hashing:
       - Generates a deterministic hash of the file content.
       - This hash acts as a stable document identifier for change detection.
       - It is later used in conjunction with a Bloom Filter to prevent re-processing
         unchanged files.

    2. Metadata Enrichment:
       - Extracts and constructs a comprehensive metadata object for each file.
       - Includes file attributes such as path, name, extension, department ownership,
         security level, and access control.
       - Augments metadata with a generated semantic description of the file content.

    3. Text Chunking:
       - Splits file content into smaller semantic chunks using a sentence-aware parser.
       - Ensures overlap between chunks to preserve contextual continuity.
       - Each chunk is assigned a sequential chunk_id for traceability.

    4. Node Construction:
       - Converts document chunks into nodes compatible with downstream vector indexing.
       - Attaches enriched metadata to each node.
       - Excludes non-semantic fields from embedding generation to improve vector quality.

    5. State Tracking (Deduplication):
       - Registers the file content hash in a Bloom Filter.
       - Enables efficient detection of previously processed files with minimal memory usage.
       - Supports scalable ingestion pipelines by avoiding redundant computation.


    Output:
    -------
    Returns a list of enriched nodes, each containing:
        - Text chunk
        - Structured metadata
        - Chunk index within the original document

    These nodes are ready to be embedded and stored in a vector database.
    """
    def __init__(self):
        self.instance_DescriptionService = DescriptionService()
        self.instance_BloomStateService = BloomStateService()
        self.node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=100)


    
    def _making_hash(self, path_file):
        return calculate_file_hash(path_file)
    
 
    def process_single_file1(self, payload):
        """ Making Final Metadeta befor Vectorize """

        
        hash_content = self._making_hash(payload['path'])
        file_description = self.instance_DescriptionService.file_description(payload['path'])
 


        node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=100)
        try:
   
            reader = SimpleDirectoryReader(input_files=[payload['path']], encoding= "utf-8") #file_extractor=node_parser
            documents = reader.load_data()

            nodes = node_parser.get_nodes_from_documents(documents=documents)
 
            final_nodes = []


            common_metadata = FileMetaDataBV(
                    path=payload['path'],
                    name=payload.get('name', os.path.basename(payload['path'])),
                    dept_id=str(payload['dept_id']),
                    extension=payload.get('extension', ''),
                    description= file_description,
                    last_modified=str(payload.get('last_modified', '')),
                    document_id= str(hash_content),
                    content_type=payload.get('content_type', 'text'),
                    security_level=payload.get('security_level', 0),
                    access_departments=payload.get('access_departments', [])
                )
            for index, node in enumerate(nodes):
    
                metadata_obj = common_metadata.model_copy()
                metadata_obj = FileMetaDataBV(  
                    chunk_id=index, 
                )

                node.metadata = metadata_obj.model_dump()
                node.excluded_embed_metadata_keys = ['path', 'chunk_id'] 
                
                final_nodes.append(node)

            self.instance_BloomStateService.add_hash(hash_content)
   

            return final_nodes
        except Exception as e:
            print(f"Error processing {payload['path']}: {e}")

            return []
    
    def process_single_file(self, payload):
        
        
        path = payload['path']
        
        try:
            
            with ThreadPoolExecutor(max_workers=4) as executer:
                future_hash = executer.submit(self._making_hash, path)
                future_desc = executer.submit(self.instance_DescriptionService.file_description, path)

                hash_content = future_hash.result()
                file_description = future_desc.result()
            
           
            common_metadata = {
                "path": path,
                "name": payload.get('name', os.path.basename(path)),
                "dept_id": str(payload['dept_id']),
                "extension": payload.get('extension', os.path.splitext(path)[1]),
                "description": file_description,
                "last_modified": str(payload.get('last_modified', '')),
                "document_id": str(hash_content),
                "content_type": payload.get('content_type', 'text'),
                "security_level": payload.get('security_level', 0),
                "access_departments": payload.get('access_departments', [str(payload['dept_id'])])
            }

          
            
            reader = SimpleDirectoryReader(input_files=[path], encoding="utf-8")
            documents = reader.load_data()
            nodes = self.node_parser.get_nodes_from_documents(documents=documents)

            final_nodes = []
            
           
            for index, node in enumerate(nodes):
      
                node_meta = common_metadata.copy()
                node_meta["chunk_id"] = index
                
       
                node.metadata = node_meta
                node.excluded_embed_metadata_keys = ['path', 'chunk_id', 'last_modified']
                
                final_nodes.append(node)

            self.instance_BloomStateService.add_hash(hash_content)

            return final_nodes

        except Exception as e:
            print(f"Error processing {path}: {str(list(e.__traceback__))}")
            return []

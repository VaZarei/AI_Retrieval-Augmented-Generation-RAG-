from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
import os
from concurrent.futures import ProcessPoolExecutor 
from src.bll.models import FileMetaDataBV
from src.utils import get_batches




def process_single_file(payload):
    """ Making Final Metadeta befor Vectorize """

    node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=50)

    try:
        # print("process file****************************************** : ",payload['path'],  (payload), sep="\n")
        reader = SimpleDirectoryReader(input_files=[payload['path']], encoding= "utf-8") #file_extractor=node_parser
        documents = reader.load_data()

        nodes = node_parser.get_nodes_from_documents(documents=documents)
        # print(nodes)
        final_nodes = []
        for index, node in enumerate(nodes):
            print("index: ", index)
            # print("node: ", node)
            metadata_obj = FileMetaDataBV(
                path=payload['path'],
                name=payload.get('name', os.path.basename(payload['path'])),
                dept_id=str(payload['dept_id']),
                extension=payload.get('extension', ''),
                description=payload.get('description', ''),
                last_modified=str(payload.get('last_modified', '')),
                document_id=str(payload.get('content_hash', '0')), # هش اصلی فایل
                chunk_id=index, # ردیف چانک در این فایل
                content_type=payload.get('content_type', 'text'),
                security_level=payload.get('security_level', 0),
                access_departments=payload.get('access_departments', [])
            )

            # print("metadata_obj: ", metadata_obj)
            node.metadata = metadata_obj.model_dump()

            # برای اطمینان از اینکه در وکتور استور هم این آیدی قابل جستجو باشد:
            node.excluded_embed_metadata_keys = ['path', 'chunk_id'] # این فیلدها در بردار تاثیر نگذارند
            
            final_nodes.append(node)
            
        return final_nodes
    except Exception as e:
        print(f"Error processing {payload['path']}: {e}")
        return []
    








#     # --- بدنه اصلی پردازش ---
# for batch in get_batches(new_files_gen, batch_size=50):
#     all_batch_nodes = []
    
#     # استفاده از ProcessPoolExecutor برای موازی‌سازی سنگین
#     with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
#         results = list(executor.map(process_single_file, batch))
        
#     for nodes in results:
#         if nodes:
#             all_batch_nodes.extend(nodes)

#     # ارسال به دیتابیس وکتوری
#     if all_batch_nodes:
#         vector_store.add_nodes(all_batch_nodes)
        
#         # ثبت در بلوم‌فیلتر پس از موفقیت
#         for payload in batch:
#             bloom_filter.add(payload['content_hash'])
#         bloom_filter.save_status()

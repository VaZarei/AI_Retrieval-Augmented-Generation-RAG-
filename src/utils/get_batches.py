from src.dal.bloom_service import BloomStateService
from src.utils.hash_util import calculate_file_hash


   
def making_hash(path_file):
    return calculate_file_hash(path_file)

def get_batches(file_generator, batch_size):
    """
    Makink batch of generators to keep performance of the memory
    """

    instance_BloomStateService = BloomStateService()
    batch = []
    for file in file_generator:

        hash_file_code = making_hash(file['path'])
        hash_check_bool = instance_BloomStateService.is_already_processed(hash_file_code)
        
        if not hash_check_bool:
            print("has not been reserved...")
            batch.append(file)
            if len(batch)==batch_size:
                yield batch
                batch = []
            
            if batch:
                yield batch

        





















# def get_batches(file_generator, batch_size):
#     """
#     Makink batch of generators to keep performance of the memory
#     """

#     batch = []
#     for file in file_generator:
#         batch.append(file)
#         if len(batch)==batch_size:
#             yield batch
#             batch = []

#     if batch:
#         yield batch




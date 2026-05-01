
from src.utils.hash_util import calculate_file_hash
from src.dal.bloom_service import BloomStateService


class HashBloomCheck:
    def __init__(self, bloom_filter_storage_path):
        self.bl_st_path = bloom_filter_storage_path
        self.bloom_instance = BloomStateService(self.bl_st_path)

    
    def _making_hash(self, path_file):
        return calculate_file_hash(path_file)
    
    def bloom_check(self, path_file):
        return self.bloom_instance.is_already_processed(self._making_hash(path_file))
    




# test = hash_bloom_check()
# print(test.bloom_check("../bank/pic.jpg"))
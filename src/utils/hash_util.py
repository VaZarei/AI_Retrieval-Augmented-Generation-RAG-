import hashlib

def calculate_file_hash(file_path: str, chunk_size: int = 8192) -> str:
    """ Making content hash"""
    md5 = hashlib.md5()
    
    with open(file_path, 'rb') as f:
        while chunk := f.read(chunk_size):
            md5.update(chunk)
    return md5.hexdigest()



# print(calculate_file_hash("../../../bank/pic.jpg"))
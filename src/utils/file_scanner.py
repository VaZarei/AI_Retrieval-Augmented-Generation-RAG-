import os
import threading
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from queue import Queue, Empty
from typing import Generator, List, Dict, Set, Union, Optional, Any

class FileScanner:
    """A memory-efficient streaming file scanner for massive file systems.

    This class utilizes a multi-threaded producer-consumer pattern to scan 
    large directories. It yields metadata as a generator, ensuring a 
    minimal memory footprint (O(1) space complexity relative to the total 
    number of files). It is designed for high-throughput I/O operations.

    Attributes:
        target_exts (Set[str]): Normalized set of extensions to match.
        max_workers (int): Maximum number of concurrent I/O threads.
        total_scanned (int): Atomic counter for total files encountered.
    """

    def __init__(self, target_extensions: List[str], max_workers: int = 20):
        """Initializes the scanner with search criteria and concurrency limits.

        Args:
            target_extensions: A list of extensions to look for (e.g., ['pdf', 'docx']).
            max_workers: The number of threads to use for scanning. Defaults to 20.
        """
        self.target_exts: Set[str] = {
            (ext if ext.startswith('.') else '.' + ext).lower() 
            for ext in target_extensions
        }
        self.max_workers = max_workers
        self.total_scanned = 0
        self._stats_lock = threading.Lock()

    def scan(self, root_dir: str, threshold_time: Optional[Union[str, datetime]] = None) -> Generator[Dict[str, Any], None, None]:
        """Starts a multi-threaded scan and streams file metadata.

        This method coordinates multiple worker threads to traverse the file system.
        It uses a results queue with a backpressure limit to prevent memory bloat
        if the consumer (caller) is slower than the producer (scanner).

        Args:
            root_dir: The absolute or relative path to the starting directory.
            threshold_time: A filter to categorize files as 'new'. 
                Accepts ISO string 'YYYY-MM-DD HH:MM:SS' or datetime object.

        Yields:
            A dictionary containing:
                - path (str): Absolute file path.
                - is_match (bool): True if extension matches target_exts.
                - is_new (bool): True if matched AND modified after threshold.
                - extension (str): The file's extension.
                - last_modified (str): ISO formatted modification time.
                - size_bytes (int): File size in bytes.

        Note:
            The scan is thread-safe and can handle PermissionError by skipping 
            unauthorized directories.
        """
        self.total_scanned = 0
        
        # Threshold Normalization
        ts_threshold = None
        if threshold_time:
            if isinstance(threshold_time, str):
                ts_threshold = datetime.strptime(threshold_time, '%Y-%m-%d %H:%M:%S').timestamp()
            else:
                ts_threshold = threshold_time.timestamp()

        # Queues for internal coordination
        dir_queue: Queue = Queue()      # Producers pick directories from here
        results_queue: Queue = Queue(maxsize=1000)  # Backpressure limit for memory safety
        
        dir_queue.put(root_dir)
        active_workers = 0
        worker_lock = threading.Lock()
        stop_event = threading.Event()

        def _worker():
            nonlocal active_workers
            while not stop_event.is_set():
                try:
                    current_path = dir_queue.get(timeout=0.5)
                    with worker_lock:
                        active_workers += 1
                    
                    try:
                        with os.scandir(current_path) as it:
                            for entry in it:
                                if entry.is_dir(follow_symlinks=False):
                                    dir_queue.put(entry.path)
                                elif entry.is_file():
                                    meta = self._process_entry(entry, ts_threshold)
                                    # Blocks if consumer is slow, preventing OOM
                                    results_queue.put(meta) 
                    except (PermissionError, OSError):
                        pass 
                    finally:
                        with worker_lock:
                            active_workers -= 1
                        dir_queue.task_done()
                except Empty:
                    if active_workers == 0:
                        break
            
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(_worker) for _ in range(self.max_workers)]
            
            # Stream results to the caller
            while True:
                try:
                    file_meta = results_queue.get(timeout=0.1)
                    yield file_meta
                    results_queue.task_done()
                except Empty:
                    if all(f.done() for f in futures) and results_queue.empty():
                        break

    def _process_entry(self, entry: os.DirEntry, ts_threshold: Optional[float]) -> Dict[str, Any]:
        """Internal helper to extract metadata from an os.DirEntry.

        Args:
            entry: The DirEntry object from os.scandir.
            ts_threshold: The normalized timestamp for 'new' categorization.

        Returns:
            A dictionary containing the standardized file metadata.
        """
        name = entry.name
        dot_index = name.rfind('.')
        ext_lower = name[dot_index:].lower() if dot_index != -1 else "no_ext"
        
        f_stat = entry.stat()
        m_time_ts = f_stat.st_mtime
        is_match = ext_lower in self.target_exts
        
        # Categorization logic
        is_new = is_match and (ts_threshold is None or m_time_ts > ts_threshold)

        with self._stats_lock:
            self.total_scanned += 1

        return {
            'path': entry.path,
            'is_match': is_match,
            'is_new': is_new,
            'extension': ext_lower,
            'last_modified': datetime.fromtimestamp(m_time_ts).isoformat(sep=' ', timespec='seconds'),
            'size_bytes': f_stat.st_size
        }

    def get_total_scanned_count(self) -> int:
        """Returns the total number of files processed during the last scan.

        Returns:
            Total count of files (int).
        """
        return self.total_scanned

# -------------------------------

# def load_departments(path):

#     with open(path, "r", encoding="utf-8") as f:

#         data = json.load(f)

#     return data["departments"]

# def process_file(file_info):

#     if file_info["is_new"]:

#         print(f"🚀 NEW: {file_info['path']}")

#         # vectorization pipeline

#     elif file_info["is_match"]:

#         print(f"😴 OLD: {file_info['path']}")


# def scan_department(department, threshold_time):

#     scanner = FileScanner(
#         department["target_extensions"]
#     )

#     for folder in department["folders"]:

#         for file_info in scanner.scan(
#             folder,
#             threshold_time=threshold_time
#         ):

#             process_file(file_info)

#     print(
#         f"📊 Finished {department['dept_id']} | "
#         f"Total: {scanner.get_total_scanned_count()}"
#     )






# path = "./others/source_address.json"

# departments = load_departments(path)

# for department in departments:

#     scan_department(
#         department,
#         threshold_time="2025-04-29 22:00:00"
#     )


# for department in departments:
#     scan_department(department)




# path = "./others/source_address.json"
# with open(path , "r", encoding="utf-8") as root_path:
#     root_path = json.load(root_path)
#     for i, j in root_path.items():
#         for key in j:

#             scanner = FileScanner(key["target_extensions"])
#             for folder in key["folders"]:
              
#                 for file_info in scanner.scan(folder, threshold_time="2025-04-29 22:00:00"):
             
#                     if file_info['is_new']:
#                         print(f"🚀 Processing NEW file for VectorDB: {file_info['path']}")
#                         # همین‌جا کد وکتورایز را صدا بزن
                    
#                     elif file_info['is_match']:
#                         print(f"😴 Skipping OLD file: {file_info['path']}")
                        
#                     # در هر لحظه فقط اطلاعات همین یک فایل در رم است!

#                 print(f"📊 Scan finished. Total encountered: {scanner.get_total_scanned_count()}")
                            






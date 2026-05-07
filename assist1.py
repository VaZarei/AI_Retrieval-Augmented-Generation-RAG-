import asyncio
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor

# --- بخش اول: پردازش سنگین (CPU-bound) ---
def chunk_document(doc_id, content):
    """
    این تابع در یک پروسس جداگانه اجرا می‌شود تا GIL را دور بزند.
    عملیات Chunking و تمیزکاری متن اینجا انجام می‌شود.
    """
    print(f"DEBUG: Processing doc {doc_id} in a separate process...")
    # شبیه‌سازی کار سنگین CPU
    chunks = [content[i:i+100] for i in range(0, len(content), 100)]
    time.sleep(0.5) 
    return chunks

# --- بخش دوم: ارتباط با محیط بیرون (I/O-bound) ---
async def get_embedding_from_api(chunk):
    """
    ارسال درخواست به مدل هوش مصنوعی به صورت غیرمسدودکننده.
    """
    # شبیه‌سازی درخواست شبکه
    await asyncio.sleep(0.1)
    return [0.12, 0.45, 0.88] # خروجی فرضی Embedding

async def worker(queue, doc_id):
    """
    یک Worker که به صورت Async کار می‌کند.
    """
    while True:
        chunk = await queue.get()
        try:
            embedding = await get_embedding_from_api(chunk)
            # اینجا نتیجه در Vector Database ذخیره می‌شود
            # await vector_db.save(doc_id, chunk, embedding)
        finally:
            queue.task_done()

# --- بخش سوم: مدیریت کل جریان (Orchestrator) ---
async def run_pipeline(documents):
    # ۱. ایجاد یک Queue برای مدیریت تکه‌ها (Backpressure)
    queue = asyncio.Queue(maxsize=50)
    
    # ۲. ایجاد پروسس پول برای بخش محاسباتی
    loop = asyncio.get_running_loop()
    executor = ProcessPoolExecutor(max_workers=multiprocessing.cpu_count())

    # ۳. استارت زدن مصرف‌کننده‌ها (Consumers)
    workers = [asyncio.create_task(worker(queue, i)) for i in range(5)]

    # ۴. فرآیند اصلی
    for doc_id, content in documents.items():
        # سپردن کار سنگین به Multiprocessing و دریافت نتیجه به صورت Async
        chunks = await loop.run_in_executor(executor, chunk_document, doc_id, content)
        
        for c in chunks:
            # قرار دادن در صف برای پردازش شبکه (Embedding)
            # اگر صف پر باشد، اینجا منتظر می‌ماند (Backpressure)
            await queue.put(c)

    # ۵. صبر برای اتمام تمام کارها
    await queue.join()
    for w in workers:
        w.cancel()
    executor.shutdown()

if __name__ == "__main__":
    # دیتای فرضی
    fake_docs = {i: "This is a very long text... " * 100 for i in range(10)}
    
    start = time.perf_counter()
    asyncio.run(run_pipeline(fake_docs))
    print(f"Pipeline finished in {time.perf_counter() - start:.2f} seconds.")
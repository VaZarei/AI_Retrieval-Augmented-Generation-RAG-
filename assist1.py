# import time
# from concurrent.futures import ProcessPoolExecutor

# # تابعی که پردازنده را درگیر می‌کند
# def heavy_computation(n):
#     print(f"Processing {n}...")
#     result = sum(i * i for i in range(n))
#     return result

# if __name__ == "__main__":
#     numbers = [10_000_000, 11_000_000, 12_000_000, 33_000_000]
    
#     start_time = time.perf_counter()

#     # ایجاد یک استخر از پروسه‌ها
#     # معمولاً تعداد پروسه‌ها برابر با تعداد هسته‌های CPU شما در نظر گرفته می‌شود
#     with ProcessPoolExecutor() as executor:
#         # متد map تابع را روی تمام اعضای لیست اجرا می‌کند
#         results = list(executor.map(heavy_computation, numbers))

#     end_time = time.perf_counter()

#     print(f"Results: {results}")
#     print(f"Finished in {end_time - start_time:.2f} seconds")






import asyncio
from concurrent.futures import ProcessPoolExecutor
import time

def cpu_heavy_task(n):
    return sum(i * i for i in range(n))

async def main():
    loop = asyncio.get_running_loop()
    
    # 1. ایجاد Executor
    with ProcessPoolExecutor() as pool:
        # 2. اجرای کار سنگین در پروسه جداگانه بدون بلاک کردن Event Loop
        result = await loop.run_in_executor(pool, cpu_heavy_task, 10_000_000_00)
        print(f"Result is: {result}")

if __name__ == "__main__":
    start= time.perf_counter()
    asyncio.run(main())
    end= time.perf_counter()

    print("Time: ", end - start)

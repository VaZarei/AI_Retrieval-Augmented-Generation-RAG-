from llama_index.embeddings.huggingface import HuggingFaceEmbedding
import torch

# بررسی وجود کارت گرافیک برای افزایش سرعت
device_type = "cuda" if torch.cuda.is_available() else "cpu"

# تعریف مدل امبدینگ
embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5", # یا مدل چندزبانه: "intfloat/multilingual-e5-small"
    device=device_type,
    embed_batch_size=100, # تعداد نودهایی که همزمان به بردار تبدیل می‌شوند
    cache_folder="./model_cache" # ذخیره مدل در لوکال برای دفعات بعدی
)

print(f"✅ Embedding model loaded on: {device_type}")
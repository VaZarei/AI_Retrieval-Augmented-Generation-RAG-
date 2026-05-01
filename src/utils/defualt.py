import redis

r = redis.Redis(host='redis', port=6379)
print(r.ping())


from qdrant_client import QdrantClient

client = QdrantClient(host="qdrant", port=6333)
print(client.get_collections())




import os
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    load_index_from_storage,
    Settings
)
from llama_index.core.tools import QueryEngineTool, ToolMetadata
from llama_index.core.agent import ReActAgent,AgentInput
import asyncio
from llama_index.core.workflow import Context




os.environ["GOOGLE_API_KEY"] = "AIzaSyCFKDm_xg_8LoN6Agb7IdIHZEIUZtdDztI"


# تنظیمات اصلی
Settings.llm = GoogleGenAI(model="models/gemini-2.5-flash-lite")
Settings.embed_model = GoogleGenAIEmbedding(model_name="models/gemini-embedding-001")




# ---------------------------------vectorized Actions---------------------------
def get_or_create_index(data_dir, storage_dir):
    if not os.path.exists(storage_dir):
        # ساخت ایندکس اگر وجود ندارد
        documents = SimpleDirectoryReader(data_dir).load_data()
        index = VectorStoreIndex.from_documents(documents)
        index.storage_context.persist(persist_dir=storage_dir)
        print(f"Index created in {storage_dir}")
    else:
        # لود کردن از StorageContext
        storage_context = StorageContext.from_defaults(persist_dir=storage_dir)
        index = load_index_from_storage(storage_context)
        print(f"Index loaded from {storage_dir}")
    return index


# لود کردن هر دو بخش
contract_index = get_or_create_index("./company_data/contracts_dir", "./data/storage_contracts")
finance_index = get_or_create_index("./company_data/finance_dir", "./data/storage_finance")


# -----------------------------------Add meta data--------------------------


# تبدیل ایندکس‌ها به موتور پرس‌وجو
contract_engine = contract_index.as_query_engine(similarity_top_k=3)
finance_engine = finance_index.as_query_engine(similarity_top_k=3)


# تعریف ابزارها
query_engine_tools = [
    QueryEngineTool(
        query_engine=contract_engine,
        metadata=ToolMetadata(
            name="contract_tool",
            description="Access employee contracts and salary agreements."
        ),
    ),
    QueryEngineTool(
        query_engine=finance_engine,
        metadata=ToolMetadata(
            name="finance_tool",
            description="Access actual payment records and bank transfers."
        ),
    ),
]


agent = ReActAgent(
    tools=query_engine_tools,
    llm=Settings.llm,
    verbose=False
)




# -----------------------------------Handler to answer--------------------------
async def main():


    query = "Compare Mohammad's agreed salary with his last payment and what was the last transaction number."


    response = await agent.run(user_msg=query)
    print(response)




if __name__ == "__main__":
    asyncio.run(main())








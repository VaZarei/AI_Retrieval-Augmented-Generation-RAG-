
# Enterprise-Grade Departmental RAG System

An advanced, production-ready **Retrieval-Augmented Generation (RAG)** pipeline designed for multi-departmental enterprise environments. This system implements high-performance, asynchronous document ingestion, department-specific custom metadata profiling, multi-level security access control, and a state-of-the-art hybrid search (Dense + Sparse) with Cross-Encoder re-ranking.

---

## 🚀 Key Features

* **⚡ Memory-Efficient Streaming Scanner**: Utilizes a multi-threaded producer-consumer pattern (`FileScanner`) with backpressure control. It achieves an $O(1)$ space complexity relative to the total number of files, preventing memory bloat during massive file system walks.


* **📋 Granular Department Routing**: Dynamically scopes pipeline execution across multiple operational units (**Contracts, Finance, Security, Procurement, and IT**) mapping targeted extension sets and automated folder tracking paths.


* **🎯 Context-Specific Prompt Profiling**: Injects dedicated LLM processing prompts uniquely customized per department (e.g., isolating contract numbers for `CON` or tracking hardware part numbers for `IT`).


* **🧼 High-Performance State Deduplication**: Integrates persistent **Bloom Filters** (`pybloom_live`) configured with a strict `0.0001` error rate capacity up to 1,000,000 documents to completely bypass unchanged file content.


* **🛡️ Multi-Level Security Masking (RBAC)**: Enforces document isolation based on clearance levels directly inside Qdrant. Non-semantic tracking variables (e.g., `path`, `chunk_id`) are automatically hidden using `excluded_embed_metadata_keys` to keep embeddings highly dense.


* **🔍 High-Fidelity Hybrid Retrieval**: Matches semantic vector paths (via **Gemini Embeddings** mapped to a `3072` vector footprint) with text-based sparse scrolling, using a `CrossEncoder` model to re-rank results instantly.


* **🔄 Resilient Cloud AI Connectivity**: Connects to commercial LLMs via `CloudAILLM` powered by the ultra-fast `gemini-2.5-flash-lite` infrastructure. It includes a double-try-catch exception handler to prevent query failures due to rate limiting.



---

## 🏗️ Detailed Pipeline Architecture

```
                      ┌────────────────────────────────────────┐
                      │    Multi-Departmental Local Storage    │
                      │  (Contracts, Finance, Security, etc.)  │[cite: 21]
                      └───────────────────┬────────────────────┘
                                          │
                                          ▼ (Multi-Threaded FileScanner)[cite: 6, 13]
┌───────────────┐     ┌────────────────────────────────────────┐
│  Redis State  ├────►│         IngestionOrchestrator          │
│ (Scan Threshold)    └───────────────────┬────────────────────┘
└───────────────┘                         │
                                          ▼ (Multiprocessing Pool / NodeMaker)[cite: 5]
                      ┌────────────────────────────────────────┐
                      │            FileEnrichment              │
                      │  ┌──────────────────────────────────┐  │
                      │  │  ThreadPoolExecutor (Max = 4)    │  │[cite: 12]
                      │  │  ├─► MD5 File Content Hashing    │  │[cite: 12, 15]
                      │  │  └─► Gemini 2.5 Profiling        │  │[cite: 11, 12, 22]
                      │  └──────────────────────────────────┘  │
                      │  ┌──────────────────────────────────┐  │
                      │  │  SentenceSplitter (Size: 512)    │  │[cite: 12, 22]
                      │  └──────────────────────────────────┘  │
                      └───────────────────┬────────────────────┘
                                          │
┌───────────────┐                         ▼ (Async Vector Batching)[cite: 7]
│ Bloom Filter  ├────────► [ Register Content Hash / Save to Disk ][cite: 10, 12]
│ (Deduplicate) │                         │
└───────────────┘                         ▼
                      ┌────────────────────────────────────────┐
                      │    Qdrant Cluster: oil_docs_collection │[cite: 22]
                      └────────────────────────────────────────┘

```

---

## 📂 Repository Layout

```text
├── config/
│   ├── departments.json        # Centralized multi-department schema configurations[cite: 19, 21, 22]
│   └── setting.py              # System configuration and structural settings client[cite: 1, 3, 7, 8, 9, 10, 11, 22]
├── src/
│   ├── bll/                    # Business Logic Layer
│   │   ├── description_service.py # Core classification routing logic[cite: 1, 12]
│   │   ├── hash_bloom_process.py  # Check verification logic hooks[cite: 2, 19]
│   │   ├── models.py           # Pydantic schemas (FileOutputSchema, FileMetaDataBV)[cite: 4, 12, 19]
│   │   ├── node_maker.py       # Orchestrated threshold batch splitter[cite: 5, 19]
│   │   └── scanner_service.py  # IngestionOrchestrator thread coordinator[cite: 6, 19]
│   ├── dal/                    # Data Access Layer
│   │   ├── bloom_service.py     # Bloom Filter persistent disk controllers[cite: 2, 10, 12, 14]
│   │   ├── qdrant_repository.py # Scroll / query interface wrappers[cite: 3, 8]
│   │   └── redis_client.py     # Redis engine tracking utilities[cite: 6, 9, 19]
│   ├── utils/                  # Core System Helpers
│   │   ├── cloud_ai.py          # Resilient double-try Cloud LLM connector[cite: 1, 11]
│   │   ├── file_enrichment.py   # Multi-threaded node builders and chunk parsers[cite: 5, 12]
│   │   ├── file_scanner.py      # Backpressure controlled O(1) directory parser[cite: 6, 13]
│   │   ├── get_batches.py       # Memory-optimized window slicing generator[cite: 5, 14]
│   │   ├── hash_util.py         # MD5 block digest calculations[cite: 2, 12, 14, 15]
│   │   └── prompt_organiser.py  # Standardized template rendering schemas[cite: 1, 18]
│   └── main.py                 # Primary entry point wrapper script[cite: 19]

```

---

## ⚙️ Configuration Setup (`config/departments.json`)

The system uses a declarative JSON structure to control parsing behavior across separate department spaces:

```json
{
  "departments": [
    {
      "dept_id": "CON",
      "name": "Contracts",
      "custom_prompt": "Extract the Company Name and Contract Number specifically.",
      "target_extensions": [".pdf", ".txt", ".docx", ".csv"],
      "folders": ["../bank/Contracts", ""]
    },
    {
      "dept_id": "IT",
      "name": "Information and technology",
      "custom_prompt": "Extract Item Name and Part Number (P/N) accurately.",
      "target_extensions": [".pdf", ".py", ".csv", ".txt"],
      "folders": ["../bank/IT"]
    }
  ]
}

```

---

## 🛠️ Complete Tech Stack

All operational dependencies match the required ecosystem builds exactly:

* **Orchestration & Splitting:** `llama-index-core` (v0.14.22) with a fixed `chunk_size=512`

* **Vector Database:** `qdrant-client` (v1.18.0) using collection `oil_docs_collection_v1`

* **AI Engine Platform:** `google-genai` (v2.7.0) querying `gemini-2.5-flash-lite`

* **Re-ranking Model:** `sentence-transformers` (v5.5.1)


* **State / Cache Layer:** `redis` (v7.4.0) with localized storage bin backups


## 🛠️ Complete Technical Ecosystem & Core Technologies

This architecture utilizes a modern, production-ready stack designed for high-performance data processing, asynchronous workflows, and robust security isolation.

### 1. Programming Language & Core Infrastructure
*   **Python 3.14**: The primary execution runtime, capitalizing on the latest performance improvements, enhanced async performance, and streamlined memory management for enterprise workloads.
*   **Docker & Docker Compose**: Containerization architecture providing microservice isolation for application code, cache components, and vector indices, allowing predictable infrastructure replication across on-premise industrial servers and cloud platforms.

### 2. RAG & Orchestration Framework
*   **LlamaIndex Core (v0.14.22)**: The backbone of the document indexing, node manipulation, and routing architecture[cite: 20]. 
*   **LlamaIndex Workflows**: Advanced, stateful event-driven orchestrators utilized instead of fragile, linear chains to manage complex, multi-step agent actions (e.g., verifying contract dates and coordinating automated alert pipelines).
*   **SentenceSplitter**: Configured natively within the embedding pipeline to handle structural text tokenization with a rigid chunk size of `512` and a chunk overlap of `50` to preserve context boundaries[cite: 12, 22].
*   **LlamaIndex Readers File**: Handles raw file ingestion across miscellaneous departmental binary storage formats[cite: 20].

### 3. Vector Database & Storage Engines
*   **Qdrant Client (v1.18.0) & Database Cluster**: High-performance vector database utilized to handle millions of document vectors via dense embeddings[cite: 20, 22]. It hosts the dedicated collection `oil_docs_collection_v1`[cite: 22].
*   **Qdrant Payload Filtering**: Leveraged to implement a *Hierarchical Namespace* security model. It dynamically processes structural access conditions in real-time, executing high-speed, multi-tenant vertical and horizontal authorization checks directly inside the index retrieval phase.
*   **Qdrant Snapshot API**: Configured to direct consistent database backups straight into isolated Docker storage volumes for quick recovery.

### 4. Artificial Intelligence & Embedding Models
*   **Google GenAI SDK (v2.7.0)**: Integration client driving commercial-grade inference[cite: 20, 22].
*   **Gemini 2.5 Flash Lite**: The core generative model used for fast metadata extraction, document categorization routing, and contextual query processing[cite: 22].
*   **Gemini Embedding Model (`models/gemini-embedding-001`)**: Generates dense semantic representations mapped to a `3072` vector sizing footprint for ultra-precise retrieval paths[cite: 22].
*   **Localized Small LLMs (Llama 3 8B / Mistral)**: Lightweight, cost-effective offline edge models deployed inside closed networks to read file headers and parse attributes like `doc_type`, `subject`, and `expiry_date`.
*   **Sentence-Transformers (v5.5.1)**: Utilized to drive local re-ranking processors, employing models like `ms-marco-MiniLM-L-6-v2` to evaluate query-to-chunk text matches post-retrieval[cite: 3, 20].

### 5. Caching, State & Directory Synchronizers
*   **Redis Stack (v7.4.0) & Redis Client**: Acts as a high-velocity state tracker and memory cache[cite: 6, 20, 22].
*   **Redis Semantic Caching**: Configured to save re-occurring user query text vectors to reduce external LLM API billing and decrease end-to-end response times.
*   **Redis Security Cache Layer**: Caches Active Directory groups and token access profiles with a strict 15–60 minute Time-To-Live (TTL) window to protect network endpoints from authentication bottlenecks.
*   **Pybloom Live (v4.0.0)**: High-speed bit-array Bloom Filter optimized to run with a target error rate of `0.0001` over `1,000,000` items, working in tandem with custom file-content hashing routines to prevent re-processing identical documents[cite: 10, 20, 22].
*   **LDAP3 Python Library**: Programmatically interfaces with corporate Active Directory/LDAP domain controllers to audit nested access groups (`LDAP_MATCHING_RULE_IN_CHAIN`) and mirror physical folder NTFS permissions directly into document security arrays.

### 6. Validation & Asynchronous Utilities
*   **Pydantic (v2.12.3)**: Enforces strict runtime data typing and compliance schemas across backend objects like `FileOutputSchema` and `FileMetaDataBV`[cite: 4, 20].
*   **Aiolimiter & AnyIO**: Asynchronous rate limiters that throttle incoming request rates, preventing rate-limiting blocks during batch processing[cite: 7, 20].
*   **Uvloop**: Replaces the standard asyncio loop with an ultra-fast, libuv-based execution thread layer for optimal networking performance[cite: 20].
---

## 🚦 Quick Start Guide

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/your-rag-repository.git
cd your-rag-repository

```


2. Install project dependencies:


```bash
pip install -r requirements.txt

```


3. **Configure Environment Parameters (`.env`):**
```env
GOOGLE_API_KEY=your_gemini_api_key_here

```



### Operational Usage

To spin up your automated directory matching, profiling, and database syncing pipeline, execute the main entry module:

```bash
python app/main.py

```

To execute safe multi-level semantic retrieval tasks:

```python
from src.services.hybrid_search_service import HybridSearchService

search_engine = HybridSearchService()
results = search_engine.search(
    query_text="Find contract adjustments from last quarter", 
    user_dept="CON", 
    top_k=5
)

```

---

*Built for speed, enterprise safety, and high processing efficiency.*

import os
base_dir = os.path.dirname(os.path.abspath(__file__))
os.environ["HF_HOME"] = os.path.join(base_dir, "../../../hf_cache")
os.environ["LLAMA_INDEX_CACHE_DIR"] = os.path.join(base_dir, "../../../llama_cache")
import chromadb
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.node_parser import SentenceSplitter
from llama_index.llms.ollama import Ollama

def build_chroma_index():
    print("[SYSTEM] INITIALIZING DATA INGESTION PIPELINE...")
    
    # Paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "../data/raw")
    db_dir = os.path.join(base_dir, "../index/chroma_db")
    
    os.makedirs(db_dir, exist_ok=True)
    
    # Check if data exists
    if not os.path.exists(data_dir) or not os.listdir(data_dir):
        print(f"[ERROR] No raw data found in {data_dir}")
        return
        
    print("[SYSTEM] LOADING FINANCIAL PDFs...")
    documents = SimpleDirectoryReader(data_dir).load_data()
    print(f"[SUCCESS] Loaded {len(documents)} document pages.")
    
    print("[SYSTEM] INITIALIZING LOCAL HUGGINGFACE EMBEDDINGS (100% OFFLINE)...")
    embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    # Set LlamaIndex global settings
    Settings.embed_model = embed_model
    # We will use Ollama for LLM, but for indexing we don't strictly need the LLM. 
    # Just setting local embedding is crucial to prevent API calls.
    
    print("[SYSTEM] SETTING UP CHROMADB VECTOR STORE...")
    db = chromadb.PersistentClient(path=db_dir)
    chroma_collection = db.get_or_create_collection("sec_filings_2024")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    print("[SYSTEM] CHUNKING AND EMBEDDING VECTORS... THIS MAY TAKE A MOMENT.")
    # Advanced node parsing with overlaps
    splitter = SentenceSplitter(chunk_size=512, chunk_overlap=50)
    Settings.text_splitter = splitter
    
    # Build index
    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        show_progress=True
    )
    
    print(f"\n[SUCCESS] ALL DOCUMENTS SECURELY INDEXED IN LOCAL CHROMADB AT: {db_dir}")

if __name__ == "__main__":
    build_chroma_index()

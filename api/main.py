from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
import os
import json
import faiss
import time
import numpy as np
from sentence_transformers import SentenceTransformer
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Disable HF warnings and progress bars
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hf_cache")
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

app = FastAPI(title="RAG Engine Microservice", description="SEC Filings Hybrid FAISS Retrieval with Prometheus Metrics")

# Prometheus Telemetry Metrics
RAG_REQUESTS_TOTAL = Counter("rag_requests_total", "Total RAG retrieval queries", ["endpoint", "status"])
RAG_CHUNKS_RETRIEVED = Counter("rag_chunks_retrieved_total", "Total chunks returned across queries")
RAG_LATENCY_HISTOGRAM = Histogram("rag_query_latency_seconds", "Vector search latency in seconds", buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5])

# Load model globally (FastAPI won't crash on Windows like Streamlit does)
base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, "../local_model").replace("\\", "/")
embed_model = SentenceTransformer(model_path)

@app.get("/health")
def health_check():
    return {"status": "HEALTHY", "model": "all-MiniLM-L6-v2", "engine": "FAISS FlatL2"}

@app.get("/metrics")
def get_metrics():
    """Prometheus telemetry scrape endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

def load_index(company):
    index_path = os.path.join(base_dir, f"../index/{company}/faiss.index")
    meta_path = os.path.join(base_dir, f"../index/{company}/metadata.json")
    if not os.path.exists(index_path) or not os.path.exists(meta_path):
        return None, None
    try:
        index = faiss.read_index(index_path)
        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)
    except Exception:
        return None, None
    return index, metadata

class QueryRequest(BaseModel):
    query: str
    companies: list[str]
    top_k: int = 4

@app.post("/retrieve")
def retrieve(req: QueryRequest):
    t_start = time.perf_counter()
    retrieved = []
    if not req.companies:
        RAG_REQUESTS_TOTAL.labels(endpoint="/retrieve", status="200").inc()
        return {"chunks": []}
        
    q_emb = embed_model.encode([req.query]).astype("float32")
    
    for comp in req.companies:
        index, metadata = load_index(comp)
        if index is not None:
            k = min(req.top_k, index.ntotal)
            if k == 0: continue
            distances, ids = index.search(q_emb, k=k)
            for i in ids[0]:
                if int(i) != -1 and int(i) < len(metadata):
                    retrieved.append(metadata[int(i)])
                    
    RAG_REQUESTS_TOTAL.labels(endpoint="/retrieve", status="200").inc()
    RAG_CHUNKS_RETRIEVED.inc(len(retrieved))
    RAG_LATENCY_HISTOGRAM.observe(time.perf_counter() - t_start)
    return {"chunks": retrieved}

class IngestRequest(BaseModel):
    company_name: str
    text_content: str

@app.post("/ingest")
def ingest(req: IngestRequest):
    try:
        # Overlapping chunking
        words = req.text_content.split()
        chunks = []
        chunk_size = 150
        overlap = 30
        step = chunk_size - overlap
        for i in range(0, max(1, len(words) - overlap), step):
            chunk = " ".join(words[i:i+chunk_size])
            if chunk.strip():
                chunks.append(chunk)
            
        if not chunks: raise HTTPException(status_code=400, detail="No text found")
        
        # Embed chunks
        embeddings = embed_model.encode(chunks).astype("float32")
        
        # Setup directories
        comp_dir = os.path.join(base_dir, f"../index/{req.company_name}")
        os.makedirs(comp_dir, exist_ok=True)
        
        index_path = os.path.join(comp_dir, "faiss.index")
        meta_path = os.path.join(comp_dir, "metadata.json")
        
        # Load existing or create new
        if os.path.exists(index_path):
            index = faiss.read_index(index_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                metadata = json.load(f)
        else:
            dim = embeddings.shape[1]
            index = faiss.IndexFlatL2(dim)
            metadata = []
            
        # Add to index
        index.add(embeddings)
        faiss.write_index(index, index_path)
        
        # Add metadata
        start_id = len(metadata)
        for i, chunk in enumerate(chunks):
            metadata.append({"id": f"{req.company_name}_{start_id+i}", "company": req.company_name, "page": i+1, "chunk_type": "uploaded_text", "text": chunk})
            
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f)
            
        return {"status": "success", "chunks_added": len(chunks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

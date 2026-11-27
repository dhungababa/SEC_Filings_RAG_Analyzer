from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
import os
import json
import faiss
import time
import re
import threading
import numpy as np
from sentence_transformers import SentenceTransformer
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Disable HF warnings and progress bars
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hf_cache")
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

app = FastAPI(title="RAG Engine Microservice", description="SEC Filings Hybrid FAISS Retrieval with Prometheus Metrics")

# Concurrency lock for index operations
INDEX_LOCK = threading.Lock()

# Prometheus Telemetry Metrics
RAG_REQUESTS_TOTAL = Counter("rag_requests_total", "Total RAG retrieval queries", ["endpoint", "status"])
RAG_CHUNKS_RETRIEVED = Counter("rag_chunks_retrieved_total", "Total chunks returned across queries")
RAG_LATENCY_HISTOGRAM = Histogram("rag_query_latency_seconds", "Vector search latency in seconds", buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5])

# Load model globally (FastAPI won't crash on Windows like Streamlit does)
base_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(base_dir, "../local_model").replace("\\", "/")
embed_source = model_path if os.path.exists(model_path) else "sentence-transformers/all-MiniLM-L6-v2"
embed_model = SentenceTransformer(model_path, local_files_only=True) if os.path.exists(model_path) else SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def get_safe_company_dir(company: str) -> str:
    """Sanitize company identifier to prevent Path Traversal (CWE-22) attacks.
    Strict allowlist: only alphanumeric, underscore, hyphen, 1-64 chars.
    Rejects "." bypass where clean_name equals "." resolving to index_root itself.
    """
    clean_name = (company or "").strip()
    if not clean_name or '..' in clean_name or '/' in clean_name or '\\' in clean_name or not re.match(r'^[A-Za-z0-9 _-]{1,64}$', clean_name):
        raise HTTPException(status_code=400, detail="Invalid company identifier: use only letters, digits, spaces, _ or -")
    import pathlib as _pl
    index_root = _pl.Path(os.path.abspath(os.path.join(base_dir, "../index")))
    target_dir = _pl.Path(os.path.abspath(os.path.join(str(index_root), clean_name)))
    # Reject if target IS the root itself or does not start strictly inside root
    if target_dir == index_root or not str(target_dir).startswith(str(index_root) + os.sep):
        raise HTTPException(status_code=400, detail="Path traversal detected")
    return str(target_dir)

@app.get("/health")
def health_check():
    return {"status": "HEALTHY", "model": "all-MiniLM-L6-v2", "engine": "FAISS FlatL2"}

@app.get("/metrics")
def get_metrics():
    """Prometheus telemetry scrape endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

def load_index(company: str):
    try:
        comp_dir = get_safe_company_dir(company)
    except HTTPException:
        return None, None
    index_path = os.path.join(comp_dir, "faiss.index")
    meta_path = os.path.join(comp_dir, "metadata.json")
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
    
    all_candidates = []
    for comp in req.companies:
        index, metadata = load_index(comp)
        if index is not None:
            k = min(req.top_k, index.ntotal)
            if k == 0: continue
            distances, ids = index.search(q_emb, k=k)
            for dist, idx in zip(distances[0], ids[0]):
                if int(idx) != -1 and int(idx) < len(metadata):
                    item = dict(metadata[int(idx)])
                    # Attach mathematical similarity & distance metrics
                    sim_score = round(float(1.0 / (1.0 + dist)), 4)
                    item["distance"] = round(float(dist), 4)
                    item["similarity_score"] = sim_score
                    # Prune noise below minimum semantic similarity threshold
                    if dist < 1.75:
                        all_candidates.append(item)
                        
    # Sort globally by semantic similarity descending
    all_candidates.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
    retrieved = all_candidates[:req.top_k]
                    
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
        comp_dir = get_safe_company_dir(req.company_name)
        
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
        os.makedirs(comp_dir, exist_ok=True)
        index_path = os.path.join(comp_dir, "faiss.index")
        meta_path = os.path.join(comp_dir, "metadata.json")
        
        with INDEX_LOCK:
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
                json.dump(metadata, f, indent=2)
                
        return {"status": "success", "chunks_added": len(chunks)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

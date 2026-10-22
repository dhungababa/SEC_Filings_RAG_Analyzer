"""
FAISS Vector Retrieval Module for SEC Filings RAG Analyzer.
Handles semantic search across vectorized filing chunks.
"""

import os
import json
from typing import List, Dict, Any, Tuple
import faiss
import numpy as np

def load_faiss_index(company_name: str, index_dir: str = "index") -> Tuple[Any, List[Dict[str, Any]]]:
    """
    Loads FAISS index and corresponding metadata for a given company.
    """
    comp_dir = os.path.join(index_dir, company_name)
    idx_path = os.path.join(comp_dir, "faiss.index")
    meta_path = os.path.join(comp_dir, "metadata.json")
    
    if not os.path.exists(idx_path) or not os.path.exists(meta_path):
        return None, []
        
    try:
        index = faiss.read_index(idx_path)
        with open(meta_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)
        return index, metadata
    except Exception:
        return None, []

def retrieve_chunks(query_embedding: np.ndarray, index: Any, metadata: List[Dict[str, Any]], top_k: int = 4) -> List[Dict[str, Any]]:
    """
    Performs nearest neighbor search and returns top_k matching chunks with citations.
    """
    if index is None or not metadata:
        return []
        
    k = min(top_k, index.ntotal)
    distances, indices = index.search(query_embedding, k)
    
    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if 0 <= idx < len(metadata):
            match = dict(metadata[idx])
            match["score"] = float(dist)
            results.append(match)
    return results

if __name__ == "__main__":
    print("Retrieval module ready.")

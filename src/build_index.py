import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

def build_faiss_indexes():
    print("Loading embedding model (all-MiniLM-L6-v2)...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    # Load chunks
    chunks_path = "../data/processed/all_chunks.json"
    with open(chunks_path, "r", encoding="utf-8") as f:
        all_chunks = json.load(f)
        
    # Group chunks by company
    company_chunks = {}
    for chunk in all_chunks:
        comp = chunk["company"]
        if comp not in company_chunks:
            company_chunks[comp] = []
        company_chunks[comp].append(chunk)
        
    for company, chunks in company_chunks.items():
        print(f"Building FAISS Index for {company}...")
        texts = [c["text"] for c in chunks]
        
        # Generate embeddings
        embeddings = model.encode(texts, show_progress_bar=True)
        
        # Build FAISS index
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(np.array(embeddings).astype("float32"))
        
        # Save index and metadata
        index_dir = f"../index/{company}"
        os.makedirs(index_dir, exist_ok=True)
        
        faiss.write_index(index, f"{index_dir}/faiss.index")
        with open(f"{index_dir}/metadata.json", "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=4)
            
        print(f"Saved {company} FAISS index with {len(chunks)} vectors.")

if __name__ == "__main__":
    build_faiss_indexes()

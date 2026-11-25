import os
import json
import pdfplumber
import faiss
import numpy as np

os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
from sentence_transformers import SentenceTransformer

def chunk_text(page_num, company, text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunks.append({
            "text": " ".join(chunk_words),
            "company": company,
            "page": page_num,
            "chunk_type": "narrative"
        })
        start += chunk_size - overlap
    return chunks

def build_faiss():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_dir = os.path.join(base_dir, "../data/raw")
    index_dir = os.path.join(base_dir, "../index")
    
    # Set portable HF cache & prefer local embeddings when available
    os.environ["HF_HOME"] = os.path.abspath(os.path.join(base_dir, "../../hf_cache"))
    local_model_dir = os.path.abspath(os.path.join(base_dir, "../local_model"))
    if os.path.exists(local_model_dir):
        model = SentenceTransformer(local_model_dir, local_files_only=True)
    else:
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    for filename in os.listdir(raw_dir):
        if not filename.endswith(".pdf"): continue
        
        company = filename.split("_")[0]
        pdf_path = os.path.join(raw_dir, filename)
        comp_index_dir = os.path.join(index_dir, company)
        os.makedirs(comp_index_dir, exist_ok=True)
        
        all_chunks = []
        print(f"[SYSTEM] Parsing {company} PDF using pdfplumber...")
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                # Add narrative chunks
                all_chunks.extend(chunk_text(i + 1, company, text))
                
                # Extract tables specifically to preserve row structure
                tables = page.extract_tables()
                for table in tables:
                    # Clean table strings
                    cleaned_table = []
                    for row in table:
                        cleaned_row = [str(c).replace('\n', ' ') if c else "" for c in row]
                        cleaned_table.append(" | ".join(cleaned_row))
                    
                    table_str = "\n".join(cleaned_table)
                    if len(table_str.strip()) > 5:
                        all_chunks.append({
                            "text": f"FINANCIAL TABLE:\n{table_str}",
                            "company": company,
                            "page": i + 1,
                            "chunk_type": "table"
                        })
                        
        print(f"[SYSTEM] Embedding {len(all_chunks)} chunks for {company} into FAISS...")
        texts = [c["text"] for c in all_chunks]
        embeddings = model.encode(texts, show_progress_bar=True)
        
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(np.array(embeddings).astype("float32"))
        
        faiss.write_index(index, os.path.join(comp_index_dir, "faiss.index"))
        with open(os.path.join(comp_index_dir, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(all_chunks, f)
            
    print("\n[SUCCESS] FAISS Indexing Complete.")

if __name__ == "__main__":
    build_faiss()

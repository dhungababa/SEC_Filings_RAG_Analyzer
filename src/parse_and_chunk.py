import pdfplumber
import os
import json

def chunk_text(page_num, company, year, text, chunk_size=100, overlap=20):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunks.append({
            "text": " ".join(chunk_words),
            "company": company,
            "year": year,
            "page": page_num,
            "chunk_type": "narrative",
        })
        start += chunk_size - overlap
    return chunks

def parse_and_chunk_pdf(filepath):
    filename = os.path.basename(filepath)
    company = filename.split('_')[0]
    year = filename.split('_')[-1].replace('.pdf', '')
    
    all_chunks = []
    
    with pdfplumber.open(filepath) as pdf:
        for i, page in enumerate(pdf.pages):
            page_num = i + 1
            
            # Extract Text
            text = page.extract_text() or ""
            if text.strip():
                text_chunks = chunk_text(page_num, company, year, text)
                all_chunks.extend(text_chunks)
                
            # Extract Tables
            tables = page.extract_tables()
            for table in tables:
                # Convert table to readable string format for the LLM
                table_str = "\n".join([" | ".join([str(cell) if cell else "" for cell in row]) for row in table])
                all_chunks.append({
                    "text": f"FINANCIAL TABLE on Page {page_num}:\n{table_str}",
                    "company": company,
                    "year": year,
                    "page": page_num,
                    "chunk_type": "table"
                })
                
    return all_chunks

if __name__ == "__main__":
    raw_dir = "../data/raw"
    processed_dir = "../data/processed"
    os.makedirs(processed_dir, exist_ok=True)
    
    final_chunks = []
    
    for filename in os.listdir(raw_dir):
        if filename.endswith(".pdf"):
            print(f"Parsing and chunking {filename}...")
            filepath = os.path.join(raw_dir, filename)
            chunks = parse_and_chunk_pdf(filepath)
            final_chunks.extend(chunks)
            
    # Save processed chunks
    output_path = os.path.join(processed_dir, "all_chunks.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_chunks, f, indent=4)
        
    print(f"Successfully processed {len(final_chunks)} total chunks. Saved to {output_path}")

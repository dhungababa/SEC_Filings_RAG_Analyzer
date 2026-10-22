import os
import json

def create_notebook(path, cells):
    nb = {
        'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': [c]} for c in cells],
        'metadata': {},
        'nbformat': 4,
        'nbformat_minor': 5
    }
    with open(path, 'w') as f:
        json.dump(nb, f)

os.makedirs('notebooks', exist_ok=True)

# 01_parsing.ipynb
create_notebook('notebooks/01_parsing.ipynb', [
    '# Week 1: Document Collection & Parsing\nimport pdfplumber\nimport os\n\npdf_path = "../data/raw/TCS_2024.pdf"\n# Note: This is an exploratory notebook to test table and text extraction.',
    'def extract_page(pdf_path, page_num):\n    with pdfplumber.open(pdf_path) as pdf:\n        page = pdf.pages[page_num]\n        text = page.extract_text()\n        tables = page.extract_tables()\n        return text, tables\n\n# text, tables = extract_page(pdf_path, 10)'
])

# 02_chunking_embeddings.ipynb
create_notebook('notebooks/02_chunking_embeddings.ipynb', [
    '# Week 2: Chunking & Embeddings\nfrom sentence_transformers import SentenceTransformer\nimport faiss\nimport numpy as np\n\n# Initialize model\nmodel = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")',
    '# Test embedding\nsample_text = ["TCS reported strong revenue growth in Q4."]\nembedding = model.encode(sample_text)\nprint(embedding.shape)'
])

# 03_retrieval_generation.ipynb
create_notebook('notebooks/03_retrieval_generation.ipynb', [
    '# Week 3: Generation & Citations\nimport ollama\n\nPROMPT = """\nYou are a strict SEC auditor. Answer ONLY using the context below.\nContext: TCS Revenue was 200,000 Crore.\nQuestion: What was the revenue?\n"""\n\nresponse = ollama.chat(model="llama3", messages=[{"role": "user", "content": PROMPT}])\nprint(response["message"]["content"])'
])

# 04_multi_doc.ipynb
create_notebook('notebooks/04_multi_doc.ipynb', [
    '# Week 4: Multi-Document Comparison\nimport requests\n\nquery = "Compare the revenue of TCS and Reliance."\nresponse = requests.post("http://localhost:8090/retrieve", json={"query": query, "companies": ["TCS", "Reliance"]})\n\nchunks = response.json().get("chunks", [])\nprint(f"Retrieved {len(chunks)} chunks across multiple documents for cross-comparison.")'
])
print("Notebooks created.")

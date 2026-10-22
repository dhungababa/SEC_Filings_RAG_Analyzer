"""
Text Chunking Module for SEC Filings RAG Analyzer.
Splits document text into overlapping token/word chunks for FAISS vector indexing.
"""

from typing import List, Dict, Any

def chunk_text(text: str, chunk_size: int = 150, overlap: int = 30) -> List[str]:
    """
    Splits text into sliding-window overlapping chunks.
    """
    words = text.split()
    chunks = []
    step = max(1, chunk_size - overlap)
    for i in range(0, max(1, len(words) - overlap), step):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk.strip())
    return chunks

def chunk_pages(pages: List[Dict[str, Any]], chunk_size: int = 150, overlap: int = 30) -> List[Dict[str, Any]]:
    """
    Chunks a list of page objects, preserving page numbers in metadata.
    """
    chunked_docs = []
    for page in pages:
        p_num = page.get("page_number", 1)
        raw_chunks = chunk_text(page.get("text", ""), chunk_size=chunk_size, overlap=overlap)
        for c in raw_chunks:
            chunked_docs.append({
                "text": c,
                "page": p_num
            })
    return chunked_docs

if __name__ == "__main__":
    print("Chunker module ready.")

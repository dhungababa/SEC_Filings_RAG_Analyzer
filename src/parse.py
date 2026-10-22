"""
PDF Document Parsing Module for SEC Filings RAG Analyzer.
Extracts clean narrative text and financial figures from PDF filings.
"""

import os
from typing import List, Dict, Any
import pypdf

def parse_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Parses a PDF file page-by-page and returns structured page dictionaries.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF filing not found at: {file_path}")
    
    pages_data = []
    reader = pypdf.PdfReader(file_path)
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        clean_text = " ".join(text.split())
        if clean_text:
            pages_data.append({
                "page_number": idx + 1,
                "text": clean_text
            })
    return pages_data

if __name__ == "__main__":
    print("PDF Parser module ready.")

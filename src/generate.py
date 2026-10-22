"""
Response Generation and Prompt Formatting Module for SEC Filings RAG Analyzer.
"""

from typing import List, Dict, Any
import requests

def build_rag_prompt(query: str, retrieved_chunks: List[Dict[str, Any]]) -> str:
    """
    Constructs a hallucination-resistant prompt with page citations.
    """
    context_blocks = []
    for c in retrieved_chunks:
        comp = c.get("company", "Company")
        page = c.get("page", 1)
        text = c.get("text", "")
        context_blocks.append(f"[{comp}, Page {page}]: {text}")
        
    context_str = "\n\n".join(context_blocks)
    
    prompt = f"""You are a professional Financial Analyst evaluating corporate SEC filings.
Answer the question strictly and solely based on the following verified filing excerpts.
Every numeric claim or factual finding must cite the source company and page number, e.g. (Reliance, p.4).
If the context does not contain sufficient information to answer truthfully, state clearly: 'I could not find this in the provided documents.'

CONTEXT:
{context_str}

QUESTION:
{query}

EXECUTIVE ANSWER:"""
    return prompt

def query_ollama(prompt: str, model_name: str = "llama3:latest", timeout: int = 15) -> str:
    """
    Queries local Ollama endpoint safely with timeout handling.
    """
    try:
        res = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model_name, "prompt": prompt, "stream": False},
            timeout=timeout
        )
        res.raise_for_status()
        return res.json().get("response", "")
    except Exception as e:
        return f"Ollama generation offline: {str(e)}"

if __name__ == "__main__":
    print("Generation module ready.")

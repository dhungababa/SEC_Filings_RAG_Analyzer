# RAG-Based Annual Report Analyzer

## Problem
Manually locating specific financial facts, risk disclosures, or segment performance figures in 300+ page corporate annual reports takes hours of reading. This project solves that by allowing users to instantly ask natural-language questions and receive mathematically verified, cited answers directly from the source documents.

## Data
This project indexes the official Annual Reports from:
- **Reliance Industries**
- **TCS (Tata Consultancy Services)**
- **Infosys**
- **HDFC Bank**
*(All documents were downloaded directly from their official Investor Relations pages).*

## Architecture (Microservice)
1. **Data Ingestion**: PDF parsing using `pdfplumber` to extract narrative text and specifically isolate financial tables.
2. **Vector Database**: Text chunks are embedded using `sentence-transformers/all-MiniLM-L6-v2` and stored in a **FAISS** vector database.
3. **Backend API**: A `FastAPI` microservice safely hosts the PyTorch/FAISS embeddings, isolating heavy ML tasks.
4. **Generation**: A `Streamlit` frontend queries the backend and uses **Local Llama 3** (via Ollama) or **Gemini 1.5 Flash** to generate answers with precise page-level citations.

## Example Query
**User:** What was the revenue of TCS?
**AI:** According to the financial statements, the revenue for TCS was ₹2,25,458 crore (TCS, p.14).

## Hallucination Handling
To prevent the LLM from inventing fake financial numbers, the pipeline features a strict prompt instructing the model to reply "I could not find this in the provided documents" if the answer is missing. Additionally, an automated Regex-based **Hallucination Checker** audits every numerical figure in the AI's response against the retrieved source chunks. If a number doesn't exist in the source, the UI throws a red "Hallucination Risk" warning.

## Live Demo
*(Run locally via `python -m streamlit run app/app.py` or insert Streamlit Cloud link here)*

## Tech Stack
`FastAPI`, `Streamlit`, `pdfplumber`, `sentence-transformers`, `FAISS`, `Ollama` (Llama 3), `Google Gemini API`.

## Honest Limitations
This tool only knows the specific documents that were indexed in the FAISS database. It does not have live internet access or complete financial history for any company outside of the provided PDFs. Table extraction via PDF parsing is imperfect and complex multi-column nested tables may occasionally lose structural formatting.

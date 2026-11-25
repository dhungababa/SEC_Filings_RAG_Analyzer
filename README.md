# SEC Filings Intelligence & Forensic RAG Engine

## Overview
Hybrid financial Retrieval-Augmented Generation (RAG) microservice and accounting forensics dashboard combining **FastAPI**, **FAISS (`IndexFlatL2`)**, **Sentence-Transformers (`all-MiniLM-L6-v2`)**, live **SEC EDGAR API (`data.sec.gov`)** 10-K retrieval, and deterministic accounting distress models (**Beneish M-Score, Altman Z-Score, 5-Way DuPont ROE**).

## Data Sources
- **Live SEC EDGAR 10-K Client (`src/sec_edgar_client.py`):** Pulls real-time US-GAAP 10-K filings, Risk Factors, MD&A, and XBRL financial facts directly from `data.sec.gov`.
- **Offline Benchmark Filings (`data/raw/`):** Pre-packaged structured financial disclosures for Reliance Industries, TCS, Infosys, and HDFC Bank (built via `src/generate_pdfs.py` & indexed in `index/` for instant zero-network testing).

## Architecture
1. **RAG Retrieval Microservice (`api/main.py` — FastAPI):**
   - `POST /retrieve`: Embeds queries via `all-MiniLM-L6-v2` and executes semantic nearest-neighbor search across per-company FAISS indexes.
   - `POST /ingest`: Overlapping chunk ingestion with **CWE-22 path traversal sanitization**.
   - `GET /metrics` & `GET /health`: Prometheus query latency histograms and retrieval counters.
2. **Quantitative Forensics (`src/forensic_models.py`):**
   - **Beneish 8-Variable M-Score** (earnings manipulation detection, `-1.78` hurdle).
   - **Altman Z-Score** (credit solvency & distress classification).
   - **5-Factor DuPont ROE Decomposition** (tax burden, interest burden, operating margin, asset turnover, leverage).
3. **LLM Synthesis & Grounding Checks (`src/generate.py`, `app/app.py`):**
   - Queries **Ollama (`llama3`)** locally or **Google Gemini (`gemini-2.0-flash`)** with mandatory `(Company, p.N)` citation prompts and regex numeric grounding verification (`hallucination_check`) to flag any unverified figures.

## Running & Testing
```bash
pip install -r requirements.txt
pytest tests/ -v
uvicorn api.main:app --host 127.0.0.1 --port 9002
streamlit run app/app.py
```

## Tech Stack
`Python`, `FastAPI`, `FAISS`, `Sentence-Transformers`, `Ollama (Llama 3)`, `Google Gemini API`, `SEC EDGAR API`, `pdfplumber`, `Plotly`, `Prometheus`, `Streamlit`, `Pytest`

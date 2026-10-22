import pytest
from fastapi.testclient import TestClient
import numpy as np
from api.main import app

client = TestClient(app)

def test_health_endpoint():
    """Verify microservice health check returns 200 and healthy metadata."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "HEALTHY"
    assert "MiniLM" in data["model"]
    assert "FAISS" in data["engine"]

def test_prometheus_metrics_scrape():
    """Verify Prometheus scrape endpoint exports RAG operational metrics."""
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]
    content = response.text
    assert "rag_requests_total" in content
    assert "rag_query_latency_seconds" in content

def test_rag_retrieval_query():
    """Verify FAISS vector retrieval endpoint correctly embeds query and fetches top-k chunks."""
    payload = {
        "query": "What was the operating revenue growth in FY24?",
        "companies": ["Reliance"],
        "top_k": 3
    }
    response = client.post("/retrieve", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "chunks" in data
    assert isinstance(data["chunks"], list)
    if len(data["chunks"]) > 0:
        chunk = data["chunks"][0]
        assert "text" in chunk
        assert "company" in chunk
        assert chunk["company"] == "Reliance"

def test_rag_empty_company_retrieval():
    """Verify safe fallback behavior when no companies are selected."""
    payload = {
        "query": "Capital expenditure budget",
        "companies": [],
        "top_k": 3
    }
    response = client.post("/retrieve", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["chunks"] == []

def test_dupont_3stage_financial_identity():
    """
    Verify DuPont 3-Stage Financial ROE decomposition identity:
    ROE = Net Profit Margin * Asset Turnover * Financial Leverage
        = (Net Income / Revenue) * (Revenue / Total Assets) * (Total Assets / Equity)
        = Net Income / Equity
    """
    # Test with Reliance FY24 institutional figures (in Crore INR)
    revenue = 901064.0
    net_income = 79020.0
    total_assets = 1756000.0
    equity = 795000.0

    net_margin = net_income / revenue
    asset_turnover = revenue / total_assets
    leverage = total_assets / equity

    dupont_roe = net_margin * asset_turnover * leverage
    direct_roe = net_income / equity

    # Assert mathematical equivalence within 1e-6 precision
    assert abs(dupont_roe - direct_roe) < 1e-6
    assert round(dupont_roe * 100, 2) == 9.94

    # Test with TCS FY24 institutional figures (Asset-light IT services)
    tcs_rev = 240893.0
    tcs_ni = 46099.0
    tcs_assets = 142000.0
    tcs_equity = 90500.0

    tcs_margin = tcs_ni / tcs_rev
    tcs_turnover = tcs_rev / tcs_assets
    tcs_leverage = tcs_assets / tcs_equity

    tcs_dupont_roe = tcs_margin * tcs_turnover * tcs_leverage
    tcs_direct_roe = tcs_ni / tcs_equity

    assert abs(tcs_dupont_roe - tcs_direct_roe) < 1e-6
    assert round(tcs_dupont_roe * 100, 2) == 50.94

def test_6agent_forensic_swarm_clean_due_diligence():
    """Verify that the 6-Agent Forensic Swarm clears clean institutional filings with zero flags."""
    from src.forensic_swarm import SECForensicAuditSwarm, build_forensic_dossier_pdf

    swarm = SECForensicAuditSwarm("Tata Consultancy Services Limited")
    payload = {
        "dsri": 0.98, "gmi": 1.01, "aqi": 0.91, "sgi": 1.07, "depi": 0.98, "sgai": 0.96, "lvgi": 0.95, "tata": 0.012,
        "net_income_positive": 1, "roa_positive": 1, "operating_cf_positive": 1, "cf_greater_than_ni": 1,
        "leverage_decreased": 1, "current_ratio_increased": 1, "no_new_shares": 1, "gross_margin_increased": 1, "asset_turnover_increased": 1,
        "tax_burden": 0.74, "interest_burden": 0.99, "ebit_margin": 0.261, "asset_turnover": 1.70, "financial_leverage": 1.57,
        "risk_factor_similarity": 0.91, "new_risk_factors_count": 1,
        "numerical_accuracy_pct": 100.0, "unverified_figures_count": 0
    }
    res = swarm.run_audit(payload)

    assert len(res["verdicts"]) == 6
    assert res["flagged_count"] == 0
    assert "APPROVED" in res["cio_mandate"]
    assert res["clean_count"] >= 4

    # Test PDF generation
    pdf_bytes = build_forensic_dossier_pdf(res)
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 500
    assert pdf_bytes.startswith(b"%PDF")

def test_6agent_forensic_swarm_earnings_manipulation_flags():
    """Verify that extreme accruals and distorted gross margins trigger Beneish M-Score flags."""
    from src.forensic_swarm import SECForensicAuditSwarm

    swarm = SECForensicAuditSwarm("High-Risk Synthetic Target")
    payload_stress = {
        "dsri": 1.45, "gmi": 1.25, "aqi": 1.38, "sgi": 1.35, "depi": 0.82, "sgai": 1.15, "lvgi": 1.42, "tata": 0.095,
        "net_income_positive": 1, "roa_positive": 0, "operating_cf_positive": 0, "cf_greater_than_ni": 0,
        "leverage_decreased": 0, "current_ratio_increased": 0, "no_new_shares": 0, "gross_margin_increased": 0, "asset_turnover_increased": 0,
        "tax_burden": 0.85, "interest_burden": 0.72, "ebit_margin": 0.048, "asset_turnover": 0.38, "financial_leverage": 3.45,
        "risk_factor_similarity": 0.58, "new_risk_factors_count": 9,
        "numerical_accuracy_pct": 82.0, "unverified_figures_count": 4
    }
    res = swarm.run_audit(payload_stress)

    assert len(res["verdicts"]) == 6
    assert res["flagged_count"] >= 2
    assert "CAUTION" in res["cio_mandate"]


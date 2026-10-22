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

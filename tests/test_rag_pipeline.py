import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pytest
from fastapi.testclient import TestClient
import numpy as np
sec_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if sec_root not in sys.path:
    sys.path.insert(0, sec_root)
for mod in list(sys.modules.keys()):
    if mod == "api" or mod.startswith("api."):
        del sys.modules[mod]
import api.main
app = api.main.app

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

def test_path_traversal_protection():
    """Verify CWE-22 path traversal attacks are rejected with 400 Bad Request."""
    payload = {
        "company_name": "../../etc/malicious",
        "text_content": "Unauthorized payload test"
    }
    response = client.post("/ingest", json=payload)
    assert response.status_code == 400
    assert "Invalid" in response.json()["detail"] or "Path traversal" in response.json()["detail"]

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



def test_sec_edgar_client_ticker_lookup():
    """Verify official SEC EDGAR client maps tickers to CIKs correctly."""
    from src.sec_edgar_client import SECEDGARClient
    client = SECEDGARClient()
    aapl_cik = client.get_cik_for_ticker("AAPL")
    assert aapl_cik is not None
    assert aapl_cik == "0000320193"


def test_beneish_m_score_model():
    """Verify Beneish 8-Variable earnings manipulation model calculation and thresholds."""
    from src.forensic_models import compute_beneish_m_score

    # 1. Clean filing test (TCS)
    tcs_payload = {
        "dsri": 0.98, "gmi": 1.01, "aqi": 0.91, "sgi": 1.07,
        "depi": 0.98, "sgai": 0.96, "lvgi": 0.95, "tata": 0.012
    }
    tcs_res = compute_beneish_m_score(tcs_payload)
    assert tcs_res["m_score"] <= -1.78
    assert tcs_res["is_manipulator"] is False
    assert "Low manipulation probability" in tcs_res["classification"]
    assert tcs_res["manipulation_probability"] == "Low"

    # 2. Manipulator test (High-Risk synthetic)
    stress_payload = {
        "dsri": 1.45, "gmi": 1.25, "aqi": 1.38, "sgi": 1.35,
        "depi": 0.82, "sgai": 1.15, "lvgi": 1.42, "tata": 0.095
    }
    stress_res = compute_beneish_m_score(stress_payload)
    assert stress_res["m_score"] > -1.78
    assert stress_res["is_manipulator"] is True
    assert "High probability of earnings manipulation" in stress_res["classification"]
    assert stress_res["manipulation_probability"] == "High"

    # Verify formula precision
    expected_m = (-4.84 + 0.920*1.45 + 0.528*1.25 + 0.404*1.38 + 0.892*1.35 +
                  0.115*0.82 - 0.172*1.15 + 4.037*0.095 + 0.0327*1.42)
    assert abs(stress_res["m_score"] - expected_m) < 1e-4

def test_altman_z_score_model():
    """Verify Altman Z-Score solvency model zones (Safe, Grey, Distress)."""
    from src.forensic_models import compute_altman_z_score

    # 1. Safe Zone test (Z > 2.99)
    safe_data = {"x1": 0.35, "x2": 0.58, "x3": 0.44, "x4": 2.85, "x5": 1.70}
    safe_res = compute_altman_z_score(safe_data)
    assert safe_res["z_score"] > 2.99
    assert safe_res["zone"] == "Safe Zone"
    assert safe_res["is_distressed"] is False

    # 2. Grey Zone test (1.81 <= Z <= 2.99)
    grey_data = {"x1": 0.025, "x2": 0.370, "x3": 0.073, "x4": 2.081, "x5": 0.513}
    grey_res = compute_altman_z_score(grey_data)
    assert 1.81 <= grey_res["z_score"] <= 2.99
    assert grey_res["zone"] == "Grey Zone"
    assert grey_res["is_distressed"] is False

    # 3. Distress Zone test (Z < 1.81)
    distress_data = {"x1": -0.15, "x2": -0.20, "x3": 0.02, "x4": 0.25, "x5": 0.40}
    distress_res = compute_altman_z_score(distress_data)
    assert distress_res["z_score"] < 1.81
    assert distress_res["zone"] == "Distress Zone"
    assert distress_res["is_distressed"] is True

def test_dupont_5_way_decomposition():
    """Verify 5-factor DuPont ROE decomposition and mathematical identity."""
    from src.forensic_models import compute_dupont_5_way

    # 1. Direct ratio verification
    dupont_input = {
        "tax_burden": 0.74,
        "interest_burden": 0.99,
        "operating_margin": 0.261,
        "asset_turnover": 1.70,
        "financial_leverage": 1.57
    }
    res = compute_dupont_5_way(dupont_input)
    expected_roe = 0.74 * 0.99 * 0.261 * 1.70 * 1.57
    assert abs(res["roe"] - expected_roe) < 1e-4
    assert round(res["roe_pct"], 2) == 51.03

    # 2. Raw financial values decomposition identity
    raw_data = {
        "net_income": 24000.0,
        "ebt": 32000.0,
        "ebit": 34000.0,
        "sales": 150000.0,
        "total_assets": 100000.0,
        "equity": 60000.0
    }
    raw_res = compute_dupont_5_way(raw_data)
    direct_roe = 24000.0 / 60000.0  # 0.40 or 40.0%
    assert abs(raw_res["roe"] - direct_roe) < 1e-6
    assert raw_res["roe_pct"] == 40.0

def test_forensic_radar_ui_charts():
    """Verify Plotly figure generation for radar, gauge, and waterfall charts."""
    from app.forensic_radar_ui import (
        create_beneish_radar_chart,
        create_altman_gauge_chart,
        create_dupont_waterfall_chart
    )
    from src.forensic_models import (
        compute_beneish_m_score,
        compute_altman_z_score,
        compute_dupont_5_way
    )
    import plotly.graph_objects as go

    payload = {
        "dsri": 1.01, "gmi": 1.02, "aqi": 0.94, "sgi": 1.05,
        "depi": 0.99, "sgai": 0.95, "lvgi": 0.98, "tata": 0.015,
        "x1": 0.38, "x2": 0.55, "x3": 0.33, "x4": 3.20, "x5": 1.61,
        "tax_burden": 0.73, "interest_burden": 0.995, "operating_margin": 0.207,
        "asset_turnover": 1.61, "financial_leverage": 1.16
    }
    b_res = compute_beneish_m_score(payload)
    a_res = compute_altman_z_score(payload)
    d_res = compute_dupont_5_way(payload)

    f_radar = create_beneish_radar_chart("Infosys", b_res)
    f_gauge = create_altman_gauge_chart("Infosys", a_res)
    f_waterfall = create_dupont_waterfall_chart("Infosys", d_res)

    assert isinstance(f_radar, go.Figure)
    assert isinstance(f_gauge, go.Figure)
    assert isinstance(f_waterfall, go.Figure)

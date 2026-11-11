"""
ui_theme.py — SEC Filings RAG & Forensic Audit Design System
Wall Street Equity Research & Financial Forensic Examination Terminal.
Inspired by Goldman Sachs Marquee, AlphaSense, and PitchBook Institutional.
"""
import streamlit as st

SEC_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    /* ===== CANVAS & CORE BACKGROUND ===== */
    [data-testid="stAppViewContainer"], .stApp {
        background: #090E1A !important;
        background-image: 
            radial-gradient(at 0% 0%, rgba(37, 99, 235, 0.06) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(15, 23, 42, 0.4) 0px, transparent 50%),
            linear-gradient(180deg, #090E1A 0%, #0D1527 100%) !important;
        color: #F1F5F9 !important;
        font-family: 'Inter', -apple-system, sans-serif !important;
    }

    [data-testid="stHeader"] {
        background: rgba(9, 14, 26, 0.90) !important;
        backdrop-filter: blur(16px) !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.07) !important;
    }

    #MainMenu, footer { visibility: hidden !important; }

    /* ===== TYPOGRAPHY ===== */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', sans-serif !important;
        color: #F8FAFC !important;
        font-weight: 700 !important;
        letter-spacing: -0.015em !important;
    }

    .tabular-mono, code, .stMetricValue, [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-variant-numeric: tabular-nums !important;
    }

    /* ===== STREAMLIT TAB BAR PILLS ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: #111A2E !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        padding: 5px !important;
        gap: 6px !important;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        border-radius: 7px !important;
        color: #94A3B8 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        padding: 8px 16px !important;
        transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }

    .stTabs [aria-selected="true"] {
        background: #1E2D4A !important;
        color: #60A5FA !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3), inset 0 0 0 1px rgba(96, 165, 250, 0.3) !important;
    }

    /* ===== SIDEBAR REFINEMENT ===== */
    [data-testid="stSidebar"] {
        background: #0B1120 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }

    /* ===== INSTITUTIONAL AUDIT CARDS ===== */
    .sec-metric-card {
        background: #111A2E;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 16px 18px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .sec-metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(96, 165, 250, 0.4);
    }

    .sec-metric-val {
        font-family: 'JetBrains Mono', monospace;
        font-size: 26px;
        font-weight: 700;
        color: #60A5FA;
        font-variant-numeric: tabular-nums;
        line-height: 1.2;
        margin-top: 4px;
    }

    .sec-metric-lbl {
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #64748B;
    }

    /* ===== STREAMLIT BUTTON OVERRIDES ===== */
    .stButton > button {
        background: #2563EB !important;
        background: linear-gradient(180deg, #2563EB 0%, #1D4ED8 100%) !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        letter-spacing: 0.02em !important;
        padding: 8px 18px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.15) !important;
    }

    .stButton > button:hover {
        background: linear-gradient(180deg, #1D4ED8 0%, #1E40AF 100%) !important;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3) !important;
        transform: translateY(-1px) !important;
    }

    /* ===== AUDIT PULSE ===== */
    .sec-pulse {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #3B82F6;
        box-shadow: 0 0 0 rgba(59, 130, 246, 0.4);
        animation: sec-pulse-ring 2s infinite;
        margin-right: 6px;
    }

    @keyframes sec-pulse-ring {
        0% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7); }
        70% { box-shadow: 0 0 0 7px rgba(59, 130, 246, 0); }
        100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }
</style>
"""

def inject_theme():
    """Inject institutional SEC filings RAG styling."""
    st.markdown(SEC_CSS, unsafe_allow_html=True)

def render_html(html: str):
    st.markdown(html, unsafe_allow_html=True)

def render_ecosystem_header(active_app: str = "sec"):
    """Institutional top-tier global navigation bar with live SEC audit telemetry."""
    quant_active = 'background: #0284C7; color: #FFFFFF; border-color: #38BDF8;' if active_app == 'quant' else 'background: #111A2E; color: #94A3B8; border-color: rgba(255,255,255,0.08);'
    sec_active = 'background: #2563EB; color: #FFFFFF; border-color: #60A5FA;' if active_app == 'sec' else 'background: #111A2E; color: #94A3B8; border-color: rgba(255,255,255,0.08);'
    upi_active = 'background: #E11D48; color: #FFFFFF; border-color: #FB7185;' if active_app == 'upi' else 'background: #111A2E; color: #94A3B8; border-color: rgba(255,255,255,0.08);'

    html = f"""
    <div style="background: #0B1120; border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; padding: 10px 16px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
        <div style="display: flex; align-items: center; gap: 14px;">
            <div style="display: flex; align-items: center;">
                <span class="sec-pulse"></span>
                <span style="font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #60A5FA; letter-spacing: 0.05em;">SEC EDGAR CLIENT: ACTIVE</span>
            </div>
            <div style="height: 14px; width: 1px; background: rgba(255,255,255,0.15);"></div>
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #94A3B8; display: flex; gap: 16px;">
                <span>CORPUS: <b style="color: #F8FAFC;">US-GAAP / XBRL</b></span>
                <span>HALLUCINATION GUARD: <span style="color: #10B981; font-weight: 700;">ENFORCED</span></span>
                <span>VECTOR ENGINE: <b style="color: #F8FAFC;">FAISS Flat-L2</b></span>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
            <a href="http://localhost:8501" target="_blank" style="text-decoration: none; padding: 5px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; border: 1px solid; {quant_active} transition: all 0.15s ease;">📈 Alpha Quant (8501)</a>
            <a href="http://localhost:8502" target="_blank" style="text-decoration: none; padding: 5px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; border: 1px solid; {sec_active} transition: all 0.15s ease;">📜 SEC Filing RAG (8502)</a>
            <a href="http://localhost:8503" target="_blank" style="text-decoration: none; padding: 5px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; border: 1px solid; {upi_active} transition: all 0.15s ease;">🛡️ UPI Cyber SOC (8503)</a>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def gradient_header(title: str, subtitle: str = ""):
    sub_html = f"<p style='color: #94A3B8; font-size: 14px; margin-top: 4px; font-weight: 400;'>{subtitle}</p>" if subtitle else ""
    st.markdown(f"""
    <div style="margin-bottom: 22px;">
        <h2 style="font-size: 24px; font-weight: 800; color: #F8FAFC; margin: 0; letter-spacing: -0.015em;">{title}</h2>
        {sub_html}
    </div>
    """, unsafe_allow_html=True)

def glass_metric(value: str, label: str, icon: str = ""):
    st.markdown(f"""
    <div class="sec-metric-card">
        <div class="sec-metric-lbl">{label}</div>
        <div class="sec-metric-val">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def glass_metric_row(metrics: list):
    cols = st.columns(len(metrics))
    for col, item in zip(cols, metrics):
        val = item[0]
        lbl = item[1]
        with col:
            glass_metric(val, lbl)

def glass_panel(title: str):
    st.markdown(f"""
    <div style="border-left: 3px solid #2563EB; background: #111A2E; padding: 8px 14px; border-radius: 0 6px 6px 0; margin-bottom: 14px;">
        <span style="font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; color: #60A5FA; letter-spacing: 0.05em; text-transform: uppercase;">
            {title}
        </span>
    </div>
    """, unsafe_allow_html=True)

def neon_alert(message: str, alert_type: str = "info"):
    colors = {
        "danger": ("#EF4444", "rgba(239, 68, 68, 0.10)"),
        "success": ("#10B981", "rgba(16, 185, 129, 0.10)"),
        "warning": ("#F59E0B", "rgba(245, 158, 11, 0.10)"),
        "info": ("#60A5FA", "rgba(96, 165, 250, 0.10)")
    }
    border, bg = colors.get(alert_type, ("#60A5FA", "rgba(96, 165, 250, 0.10)"))
    st.markdown(f"""
    <div style="background: {bg}; border: 1px solid {border}40; border-left: 3px solid {border}; border-radius: 6px; padding: 12px 16px; margin-bottom: 14px; color: #F1F5F9; font-size: 13px; font-weight: 500;">
        {message}
    </div>
    """, unsafe_allow_html=True)

def ai_box(content: str, border_color: str = "#2563EB"):
    st.markdown(f"""
    <div style="background: #111A2E; border: 1px solid rgba(255, 255, 255, 0.08); border-left: 3px solid {border_color}; border-radius: 8px; padding: 18px 20px; margin-bottom: 18px; color: #E2E8F0; font-size: 14px; line-height: 1.6;">
        {content}
    </div>
    """, unsafe_allow_html=True)

def cyber_terminal(content: str, title: str = "AUDIT TRACE"):
    st.markdown(f"""
    <div style="background: #090E1A; border: 1px solid #1E2D4A; border-radius: 8px; padding: 14px 18px; font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #60A5FA; margin-bottom: 16px; line-height: 1.5;">
        <span style="color: #64748B; font-weight: 700;">// {title}</span><br>
        {content}
    </div>
    """, unsafe_allow_html=True)

def section_divider():
    st.markdown("<div style='height: 1px; background: rgba(255, 255, 255, 0.08); margin: 24px 0;'></div>", unsafe_allow_html=True)

PLOTLY_DARK_LAYOUT = dict(
    paper_bgcolor='rgba(0, 0, 0, 0)',
    plot_bgcolor='rgba(17, 26, 46, 0.4)',
    font=dict(family='Inter', color='#94A3B8', size=11),
    xaxis=dict(
        gridcolor='rgba(255, 255, 255, 0.05)',
        zerolinecolor='rgba(255, 255, 255, 0.08)',
        tickfont=dict(family='JetBrains Mono', size=10, color='#64748B')
    ),
    yaxis=dict(
        gridcolor='rgba(255, 255, 255, 0.05)',
        zerolinecolor='rgba(255, 255, 255, 0.08)',
        tickfont=dict(family='JetBrains Mono', size=10, color='#64748B')
    ),
    legend=dict(font=dict(size=11, color='#94A3B8')),
    hoverlabel=dict(
        bgcolor='#111A2E',
        bordercolor='#60A5FA',
        font=dict(family='JetBrains Mono', color='#F8FAFC', size=11)
    ),
    margin=dict(l=30, r=30, t=30, b=30),
)

def apply_plotly_dark(fig):
    fig.update_layout(**PLOTLY_DARK_LAYOUT)
    return fig

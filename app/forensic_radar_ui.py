"""
forensic_radar_ui.py — Interactive Institutional Forensic Visualizations.
Renders:
1. Plotly 8-Variable Beneish Manipulation Radar / Polar Chart with Normal Benchmark Baselines
2. Altman Z-Score Gauge with Color-Coded Distress Zones
3. DuPont 5-Way Return on Equity Waterfall Decomposition
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from src.forensic_models import (
    compute_beneish_m_score,
    compute_altman_z_score,
    compute_dupont_5_way,
    get_forensic_profile
)


def create_beneish_radar_chart(company_name: str, beneish_res: dict) -> go.Figure:
    """
    Creates an 8-variable radar/polar chart contrasting company indices
    against normal non-manipulator baselines and high-risk threshold bounds.
    """
    categories = [
        "DSRI\n(Days Sales Rec.)",
        "GMI\n(Gross Margin)",
        "AQI\n(Asset Quality)",
        "SGI\n(Sales Growth)",
        "DEPI\n(Depreciation)",
        "SGAI\n(SG&A Expense)",
        "LVGI\n(Leverage Index)",
        "TATA\n(Total Accruals)"
    ]

    indices = beneish_res.get("indices", {})
    # Raw values
    comp_vals = [
        indices.get("DSRI", 1.0),
        indices.get("GMI", 1.0),
        indices.get("AQI", 1.0),
        indices.get("SGI", 1.0),
        indices.get("DEPI", 1.0),
        indices.get("SGAI", 1.0),
        indices.get("LVGI", 1.0),
        indices.get("TATA", 0.02) * 10.0  # Scaled by 10 for harmonious radial scale with ratio benchmarks
    ]
    
    # Benchmark normal baselines (Beneish 1999 non-manipulator means)
    normal_baseline = [1.031, 1.014, 1.039, 1.134, 1.001, 1.054, 1.037, 0.018 * 10.0]

    # Critical manipulation risk bounds
    risk_threshold = [1.35, 1.20, 1.25, 1.30, 0.85, 1.20, 1.30, 0.08 * 10.0]

    # Close loops for polar display
    cats_closed = categories + [categories[0]]
    comp_closed = comp_vals + [comp_vals[0]]
    norm_closed = normal_baseline + [normal_baseline[0]]
    risk_closed = risk_threshold + [risk_threshold[0]]

    fig = go.Figure()

    # Benchmark trace
    fig.add_trace(go.Scatterpolar(
        r=norm_closed,
        theta=cats_closed,
        mode='lines+markers',
        name='Benchmark Normal Baseline (Clean)',
        line=dict(color='#38bdf8', width=2, dash='dash'),
        marker=dict(size=5, symbol='circle', color='#38bdf8'),
        hoverinfo='text',
        hovertext=[f"Normal Baseline {cats_closed[i]}: {norm_closed[i]:.2f}" for i in range(len(cats_closed))]
    ))

    # High Risk Hurdle trace
    fig.add_trace(go.Scatterpolar(
        r=risk_closed,
        theta=cats_closed,
        mode='lines',
        name='Manipulation Alert Frontier',
        line=dict(color='rgba(239, 68, 68, 0.5)', width=1.5, dash='dot'),
        fill='toself',
        fillcolor='rgba(239, 68, 68, 0.05)',
        hoverinfo='skip'
    ))

    # Company actual trace
    comp_color = '#ef4444' if beneish_res.get("is_manipulator") else '#10b981'
    comp_fill = 'rgba(239, 68, 68, 0.25)' if beneish_res.get("is_manipulator") else 'rgba(16, 185, 129, 0.25)'
    
    hover_texts = [
        f"{cats_closed[i]}: {comp_closed[i]:.3f}" for i in range(len(cats_closed))
    ]
    # Correct unscaled TATA in hover
    hover_texts[7] = f"TATA (Raw Accruals): {indices.get('TATA', 0.02):.3f}"
    hover_texts[8] = hover_texts[0]

    fig.add_trace(go.Scatterpolar(
        r=comp_closed,
        theta=cats_closed,
        mode='lines+markers',
        name=f"{company_name} (Actual)",
        fill='toself',
        fillcolor=comp_fill,
        line=dict(color=comp_color, width=3),
        marker=dict(size=7, color=comp_color, symbol='diamond'),
        hoverinfo='text',
        hovertext=hover_texts
    ))

    fig.update_layout(
        title=dict(
            text=f"<b>Beneish 8-Variable Manipulation Radar</b><br><span style='font-size:11px;color:#94a3b8;'>M-Score: {beneish_res['m_score_rounded']} | Cutoff: -1.78 ({beneish_res['manipulation_probability']} Probability)</span>",
            font=dict(color='#f8fafc', size=15)
        ),
        polar=dict(
            bgcolor='rgba(15, 23, 42, 0.65)',
            radialaxis=dict(
                visible=True,
                range=[0, max(max(comp_vals) * 1.15, 1.6)],
                tickfont=dict(color='#94a3b8', size=9),
                gridcolor='rgba(255, 255, 255, 0.1)',
                linecolor='rgba(255, 255, 255, 0.1)'
            ),
            angularaxis=dict(
                tickfont=dict(color='#e2e8f0', size=10, family='JetBrains Mono, monospace'),
                gridcolor='rgba(255, 255, 255, 0.12)',
                linecolor='rgba(255, 255, 255, 0.12)'
            )
        ),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.28,
            xanchor="center",
            x=0.5,
            font=dict(color="#cbd5e1", size=10)
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=35, r=35, t=55, b=65),
        height=380
    )
    return fig


def create_altman_gauge_chart(company_name: str, altman_res: dict) -> go.Figure:
    """
    Renders an institutional Altman Z-Score gauge with 3 color-coded distress tiers.
    """
    z_score = altman_res["z_score"]
    zone = altman_res["zone"]
    bar_color = altman_res["color"]

    max_range = max(6.5, float(z_score) + 1.0)

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=z_score,
        title={'text': f"<b>Altman Z-Score Solvency Gauge</b><br><span style='font-size:12px;color:{bar_color};'>{zone} ({company_name})</span>", 'font': {'color': '#f8fafc', 'size': 15}},
        delta={'reference': 2.99, 'increasing': {'color': '#10b981'}, 'decreasing': {'color': '#ef4444'}, 'position': 'bottom'},
        gauge={
            'axis': {'range': [0, max_range], 'tickwidth': 1, 'tickcolor': '#94a3b8', 'tickfont': {'color': '#94a3b8', 'size': 10}},
            'bar': {'color': bar_color, 'thickness': 0.28},
            'bgcolor': "rgba(15, 23, 42, 0.7)",
            'borderwidth': 1,
            'bordercolor': "rgba(255, 255, 255, 0.15)",
            'steps': [
                {'range': [0, 1.81], 'color': 'rgba(239, 68, 68, 0.28)'},
                {'range': [1.81, 2.99], 'color': 'rgba(245, 158, 11, 0.28)'},
                {'range': [2.99, max_range], 'color': 'rgba(16, 185, 129, 0.28)'}
            ],
            'threshold': {
                'line': {'color': '#f8fafc', 'width': 3},
                'thickness': 0.75,
                'value': z_score
            }
        }
    ))

    fig.add_annotation(
        x=0.15, y=0.10, text="<span style='color:#ef4444;font-weight:700;'>Distress (&lt; 1.81)</span>",
        showarrow=False, font=dict(size=10, family="sans-serif")
    )
    fig.add_annotation(
        x=0.50, y=0.10, text="<span style='color:#f59e0b;font-weight:700;'>Grey (1.81 - 2.99)</span>",
        showarrow=False, font=dict(size=10, family="sans-serif")
    )
    fig.add_annotation(
        x=0.85, y=0.10, text="<span style='color:#10b981;font-weight:700;'>Safe (&gt; 2.99)</span>",
        showarrow=False, font=dict(size=10, family="sans-serif")
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#f8fafc', family="Inter, sans-serif"),
        margin=dict(l=30, r=30, t=55, b=25),
        height=320
    )
    return fig


def create_dupont_waterfall_chart(company_name: str, dupont_res: dict) -> go.Figure:
    """
    Renders a DuPont 5-factor ROE waterfall showing how operating margin, interest burden,
    tax burden, asset velocity, and capital structure leverage combine into final ROE.
    """
    tax_burden = dupont_res["tax_burden"]
    interest_burden = dupont_res["interest_burden"]
    op_margin = dupont_res["operating_margin"]
    turnover = dupont_res["asset_turnover"]
    leverage = dupont_res["financial_leverage"]
    roe_pct = dupont_res["roe_pct"]

    # Waterfall stages in percentage terms:
    # 1. Base Operating Margin (EBIT / Sales)
    base_ebit_margin = op_margin * 100.0
    # 2. Interest Burden Drag: EBIT -> EBT
    ebt_margin = base_ebit_margin * interest_burden
    interest_drag = ebt_margin - base_ebit_margin
    # 3. Tax Burden Drag: EBT -> Net Margin
    net_margin = ebt_margin * tax_burden
    tax_drag = net_margin - ebt_margin
    # 4. Asset Turnover Velocity Effect: Net Margin -> ROA
    roa = net_margin * turnover
    turnover_effect = roa - net_margin
    # 5. Financial Leverage Multiplier Effect: ROA -> ROE
    final_roe = roa * leverage
    leverage_effect = final_roe - roa

    x_labels = [
        "1. Operating Margin (EBIT/Sales)",
        "2. Interest Burden Drag (EBT/EBIT)",
        "3. Tax Burden Drag (PAT/EBT)",
        "Net Profit Margin",
        "4. Capital Velocity (Asset Turnover)",
        "5. Gearing Boost (Equity Mult.)",
        "Final ROE (PAT/Equity)"
    ]

    measures = ["relative", "relative", "relative", "subtotal", "relative", "relative", "total"]
    y_values = [
        base_ebit_margin,
        interest_drag,
        tax_drag,
        net_margin,  # subtotal computes automatically
        turnover_effect,
        leverage_effect,
        final_roe    # total computes automatically
    ]

    text_labels = [
        f"{base_ebit_margin:.1f}%",
        f"{interest_drag:+.1f}%<br>({interest_burden:.2f}x)",
        f"{tax_drag:+.1f}%<br>({tax_burden:.2f}x)",
        f"{net_margin:.1f}%",
        f"{turnover_effect:+.1f}%<br>({turnover:.2f}x)",
        f"{leverage_effect:+.1f}%<br>({leverage:.2f}x)",
        f"<b>{final_roe:.1f}%</b>"
    ]

    fig = go.Figure(go.Waterfall(
        name="DuPont 5-Way ROE Drivers",
        orientation="v",
        measure=measures,
        x=x_labels,
        textposition="outside",
        text=text_labels,
        y=y_values,
        connector={"line": {"color": "rgba(255, 255, 255, 0.25)", "dash": "dot"}},
        decreasing={"marker": {"color": "#ef4444"}},
        increasing={"marker": {"color": "#10b981"}},
        totals={"marker": {"color": "#38bdf8"}}
    ))

    fig.update_layout(
        title=dict(
            text=f"<b>DuPont 5-Factor ROE Deconstructive Waterfall</b><br><span style='font-size:11px;color:#94a3b8;'>Comprehensive DuPont ROE: {final_roe:.2f}% | Company: {company_name}</span>",
            font=dict(color='#f8fafc', size=15)
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(15, 23, 42, 0.65)',
        font=dict(color='#f8fafc', family="Inter, sans-serif"),
        xaxis=dict(
            tickfont=dict(color='#cbd5e1', size=10),
            gridcolor='rgba(255,255,255,0.06)'
        ),
        yaxis=dict(
            title=dict(
                text="Percentage Return Contribution (%)",
                font=dict(color='#94a3b8', size=11)
            ),
            tickfont=dict(color='#cbd5e1', size=10),
            gridcolor='rgba(255,255,255,0.08)'
        ),
        margin=dict(l=35, r=35, t=55, b=45),
        height=380
    )
    return fig


def render_forensic_radar_component(company_name: str, financials: dict):
    """
    Main entry point rendering the complete Forensic Radar suite in Streamlit:
    1. Beneish M-Score 8-Variable Manipulation Radar
    2. Altman Z-Score Solvency Gauge & Tier
    3. DuPont 5-Way Return on Equity Waterfall
    4. Institutional Analytical Matrix & Summary Metrics
    """
    # Merge with default profile for entity if partial data passed
    profile = get_forensic_profile(company_name)
    
    # Extract model inputs
    beneish_input = financials.get("beneish", financials) if isinstance(financials, dict) else profile["beneish"]
    # Fallback to profile keys if missing
    for k, v in profile["beneish"].items():
        if k not in beneish_input and k.upper() not in beneish_input:
            beneish_input[k] = v

    altman_input = financials.get("altman", financials) if isinstance(financials, dict) else profile["altman"]
    for k, v in profile["altman"].items():
        if k not in altman_input and k.upper() not in altman_input:
            altman_input[k] = v

    dupont_input = financials.get("dupont", financials) if isinstance(financials, dict) else profile["dupont"]
    for k, v in profile["dupont"].items():
        if k not in dupont_input and k.upper() not in dupont_input:
            dupont_input[k] = v

    # Compute models
    beneish_res = compute_beneish_m_score(beneish_input)
    altman_res = compute_altman_z_score(altman_input)
    dupont_res = compute_dupont_5_way(dupont_input)

    # Executive Overview Header Cards
    m_color = "#ef4444" if beneish_res["is_manipulator"] else "#10b981"
    z_color = altman_res["color"]
    roe_color = "#10b981" if dupont_res["roe_pct"] >= 15.0 else ("#f59e0b" if dupont_res["roe_pct"] >= 8.0 else "#ef4444")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
<div style="background: rgba(15, 23, 42, 0.85); border: 1px solid {m_color}; border-radius: 10px; padding: 14px 18px; margin-bottom: 15px;">
    <div style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">BENEISH M-SCORE MODEL</div>
    <div style="font-size: 24px; font-weight: 900; color: {m_color}; margin: 4px 0;">{beneish_res['m_score_rounded']}</div>
    <div style="font-size: 11px; color: #e2e8f0;"><b>Status:</b> {beneish_res['classification']}</div>
    <div style="font-size: 10px; color: #94a3b8; margin-top: 4px;">Cutoff: -1.78 (Lower is safer)</div>
</div>
""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
<div style="background: rgba(15, 23, 42, 0.85); border: 1px solid {z_color}; border-radius: 10px; padding: 14px 18px; margin-bottom: 15px;">
    <div style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">ALTMAN Z-SCORE SOLVENCY</div>
    <div style="font-size: 24px; font-weight: 900; color: {z_color}; margin: 4px 0;">{altman_res['z_score_rounded']}</div>
    <div style="font-size: 11px; color: #e2e8f0;"><b>Zone:</b> {altman_res['zone']}</div>
    <div style="font-size: 10px; color: #94a3b8; margin-top: 4px;">Safe: &gt;2.99 | Grey: 1.81-2.99 | Distress: &lt;1.81</div>
</div>
""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
<div style="background: rgba(15, 23, 42, 0.85); border: 1px solid {roe_color}; border-radius: 10px; padding: 14px 18px; margin-bottom: 15px;">
    <div style="font-size: 11px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">DUPONT 5-FACTOR ROE</div>
    <div style="font-size: 24px; font-weight: 900; color: {roe_color}; margin: 4px 0;">{dupont_res['roe_pct']:.2f}%</div>
    <div style="font-size: 11px; color: #e2e8f0;"><b>Operational Efficiency:</b> {dupont_res['operating_margin']*100:.1f}% EBIT</div>
    <div style="font-size: 10px; color: #94a3b8; margin-top: 4px;">Asset Velocity: {dupont_res['asset_turnover']:.2f}x | Leverage: {dupont_res['financial_leverage']:.2f}x</div>
</div>
""", unsafe_allow_html=True)

    # Visualizations Row 1: Beneish Radar & Altman Gauge
    col_radar, col_gauge = st.columns([1.1, 0.9])
    with col_radar:
        fig_radar = create_beneish_radar_chart(company_name, beneish_res)
        st.plotly_chart(fig_radar, use_container_width=True)

    with col_gauge:
        fig_gauge = create_altman_gauge_chart(company_name, altman_res)
        st.plotly_chart(fig_gauge, use_container_width=True)
        # Factor breakdown card
        factors = altman_res["factors"]
        st.markdown(f"""
<div style="background: rgba(15, 23, 42, 0.5); border-radius: 8px; padding: 10px 14px; font-size: 11px; color: #94a3b8;">
    <b>Altman Factors:</b> 
    X1 (WC/Assets): <span style="color:#f8fafc;">{factors['X1']}</span> | 
    X2 (RE/Assets): <span style="color:#f8fafc;">{factors['X2']}</span> | 
    X3 (EBIT/Assets): <span style="color:#f8fafc;">{factors['X3']}</span> | 
    X4 (Equity/Liab): <span style="color:#f8fafc;">{factors['X4']}</span> | 
    X5 (Sales/Assets): <span style="color:#f8fafc;">{factors['X5']}</span>
</div>
""", unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Visualizations Row 2: DuPont 5-Way Waterfall
    fig_waterfall = create_dupont_waterfall_chart(company_name, dupont_res)
    st.plotly_chart(fig_waterfall, use_container_width=True)

    # Analytical Breakdown Details in Expander
    with st.expander(f" Detailed Forensic Accounting Metrics & Ratio Table ({company_name})", expanded=False):
        t1, t2, t3 = st.tabs(["Beneish 8 Variables", "Altman Z Factors", "DuPont 5 Factors"])
        with t1:
            df_b = pd.DataFrame([
                {"Variable": "DSRI", "Name": "Days Sales in Receivables Index", "Value": f"{beneish_res['indices']['DSRI']:.3f}", "Benchmark": "1.031", "Formula": "(Rec_t / Sales_t) / (Rec_t-1 / Sales_t-1)"},
                {"Variable": "GMI", "Name": "Gross Margin Index", "Value": f"{beneish_res['indices']['GMI']:.3f}", "Benchmark": "1.014", "Formula": "GM_t-1 / GM_t"},
                {"Variable": "AQI", "Name": "Asset Quality Index", "Value": f"{beneish_res['indices']['AQI']:.3f}", "Benchmark": "1.039", "Formula": "[1 - (CA+PPE+Sec)/TA]_t / [1 - (CA+PPE+Sec)/TA]_t-1"},
                {"Variable": "SGI", "Name": "Sales Growth Index", "Value": f"{beneish_res['indices']['SGI']:.3f}", "Benchmark": "1.134", "Formula": "Sales_t / Sales_t-1"},
                {"Variable": "DEPI", "Name": "Depreciation Index", "Value": f"{beneish_res['indices']['DEPI']:.3f}", "Benchmark": "1.001", "Formula": "DepRate_t-1 / DepRate_t"},
                {"Variable": "SGAI", "Name": "SG&A Expenses Index", "Value": f"{beneish_res['indices']['SGAI']:.3f}", "Benchmark": "1.054", "Formula": "(SGA_t / Sales_t) / (SGA_t-1 / Sales_t-1)"},
                {"Variable": "LVGI", "Name": "Leverage Index", "Value": f"{beneish_res['indices']['LVGI']:.3f}", "Benchmark": "1.037", "Formula": "Total Debt_t / Total Debt_t-1"},
                {"Variable": "TATA", "Name": "Total Accruals to Total Assets", "Value": f"{beneish_res['indices']['TATA']:.4f}", "Benchmark": "0.018", "Formula": "(Net Income - CFO) / Total Assets"}
            ])
            st.dataframe(df_b, use_container_width=True, hide_index=True)
        with t2:
            df_a = pd.DataFrame([
                {"Factor": "X1", "Metric": "Working Capital / Total Assets", "Value": f"{altman_res['factors']['X1']:.3f}", "Weight": "1.20", "Description": "Liquidity cushion against total asset base"},
                {"Factor": "X2", "Metric": "Retained Earnings / Total Assets", "Value": f"{altman_res['factors']['X2']:.3f}", "Weight": "1.40", "Description": "Cumulative enterprise profitability & reinvestment"},
                {"Factor": "X3", "Metric": "EBIT / Total Assets", "Value": f"{altman_res['factors']['X3']:.3f}", "Weight": "3.30", "Description": "Core asset operational productivity (ROA)"},
                {"Factor": "X4", "Metric": "Market Equity / Total Liabilities", "Value": f"{altman_res['factors']['X4']:.3f}", "Weight": "0.60", "Description": "Solvency protection for funded liabilities"},
                {"Factor": "X5", "Metric": "Sales / Total Assets", "Value": f"{altman_res['factors']['X5']:.3f}", "Weight": "0.999", "Description": "Capital velocity and asset turnover efficiency"}
            ])
            st.dataframe(df_a, use_container_width=True, hide_index=True)
        with t3:
            df_d = pd.DataFrame([
                {"Stage": "1. Tax Burden", "Value": f"{dupont_res['tax_burden']:.3f}", "Description": "Net Income / EBT (Government tax retention)"},
                {"Stage": "2. Interest Burden", "Value": f"{dupont_res['interest_burden']:.3f}", "Description": "EBT / EBIT (Debt servicing drag)"},
                {"Stage": "3. Operating Margin", "Value": f"{dupont_res['operating_margin']*100:.1f}%", "Description": "EBIT / Sales (Operational profitability)"},
                {"Stage": "4. Asset Turnover", "Value": f"{dupont_res['asset_turnover']:.2f}x", "Description": "Sales / Total Assets (Capital velocity)"},
                {"Stage": "5. Financial Leverage", "Value": f"{dupont_res['financial_leverage']:.2f}x", "Description": "Total Assets / Equity (Capital structure gearing)"},
                {"Composite": "Return on Equity (ROE)", "Value": f"{dupont_res['roe_pct']:.2f}%", "Description": "1 × 2 × 3 × 4 × 5"}
            ])
            st.dataframe(df_d, use_container_width=True, hide_index=True)

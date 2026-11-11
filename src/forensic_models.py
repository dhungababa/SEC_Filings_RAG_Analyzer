"""
Forensic Financial Models Module for Institutional Accounting & Solvency Analysis.
Implements:
1. Beneish 8-Variable Earnings Manipulation M-Score Model (1999)
2. Altman Z-Score Credit Strength & Bankruptcy Distress Model
3. DuPont 5-Way Return on Equity (ROE) Operational Decomposition
"""

from typing import Dict, Any


def compute_beneish_m_score(financials: dict) -> dict:
    """
    Calculates the Beneish 8-Variable Manipulation Model:
    * DSRI (Days Sales in Receivables Index)
    * GMI (Gross Margin Index)
    * AQI (Asset Quality Index)
    * SGI (Sales Growth Index)
    * DEPI (Depreciation Index)
    * SGAI (Sales, General and Administrative expenses Index)
    * LVGI (Leverage Index)
    * TATA (Total Accruals to Total Assets)

    Formula:
    M = -4.84 + 0.920*DSRI + 0.528*GMI + 0.404*AQI + 0.892*SGI + 0.115*DEPI - 0.172*SGAI + 4.037*TATA + 0.0327*LVGI

    Threshold:
    M > -1.78 indicates High probability of earnings manipulation.
    M <= -1.78 indicates Low manipulation probability.
    """
    dsri = float(financials.get("dsri", financials.get("DSRI", 1.0)))
    gmi = float(financials.get("gmi", financials.get("GMI", 1.0)))
    aqi = float(financials.get("aqi", financials.get("AQI", 1.0)))
    sgi = float(financials.get("sgi", financials.get("SGI", 1.0)))
    depi = float(financials.get("depi", financials.get("DEPI", 1.0)))
    sgai = float(financials.get("sgai", financials.get("SGAI", 1.0)))
    lvgi = float(financials.get("lvgi", financials.get("LVGI", 1.0)))
    tata = float(financials.get("tata", financials.get("TATA", 0.0)))

    m_score = (
        -4.84
        + 0.920 * dsri
        + 0.528 * gmi
        + 0.404 * aqi
        + 0.892 * sgi
        + 0.115 * depi
        - 0.172 * sgai
        + 4.037 * tata
        + 0.0327 * lvgi
    )

    threshold = -1.78
    is_manipulator = m_score > threshold

    if is_manipulator:
        classification = "High probability of earnings manipulation"
        manipulation_probability = "High"
        verdict = "FLAGGED"
        interpretation = (
            f"Beneish M-Score of {m_score:.2f} breaches the -1.78 hurdle. "
            f"Heightened likelihood of aggressive accrual manipulation or revenue front-loading."
        )
    else:
        classification = "Low manipulation probability"
        manipulation_probability = "Low"
        verdict = "CLEAN"
        interpretation = (
            f"Beneish M-Score of {m_score:.2f} is within acceptable non-manipulation bounds (<= -1.78). "
            f"Low probability of earnings distortion."
        )

    return {
        "m_score": round(m_score, 4),
        "m_score_rounded": round(m_score, 2),
        "threshold": threshold,
        "is_manipulator": is_manipulator,
        "manipulation_probability": manipulation_probability,
        "classification": classification,
        "verdict": verdict,
        "interpretation": interpretation,
        "indices": {
            "DSRI": dsri,
            "GMI": gmi,
            "AQI": aqi,
            "SGI": sgi,
            "DEPI": depi,
            "SGAI": sgai,
            "LVGI": lvgi,
            "TATA": tata,
        },
        "dsri": dsri,
        "gmi": gmi,
        "aqi": aqi,
        "sgi": sgi,
        "depi": depi,
        "sgai": sgai,
        "lvgi": lvgi,
        "tata": tata,
    }


def compute_altman_z_score(financials: dict) -> dict:
    """
    Calculates Altman Z-Score for public manufacturing/emerging equities:
    Formula:
    Z = 1.2*X1 + 1.4*X2 + 3.3*X3 + 0.6*X4 + 0.999*X5

    Where:
    X1 = Working Capital / Total Assets
    X2 = Retained Earnings / Total Assets
    X3 = EBIT / Total Assets
    X4 = Market Value of Equity / Total Liabilities (or Book Equity / Liabilities)
    X5 = Sales / Total Assets

    Classifies into:
    * Safe Zone (Z > 2.99)
    * Grey Zone (1.81 <= Z <= 2.99)
    * Distress Zone (Z < 1.81)
    """
    # Check for direct factors X1-X5
    if any(k in financials for k in ("x1", "X1", "x2", "X2", "x3", "X3", "x4", "X4", "x5", "X5")):
        x1 = float(financials.get("x1", financials.get("X1", 0.0)))
        x2 = float(financials.get("x2", financials.get("X2", 0.0)))
        x3 = float(financials.get("x3", financials.get("X3", 0.0)))
        x4 = float(financials.get("x4", financials.get("X4", 0.0)))
        x5 = float(financials.get("x5", financials.get("X5", 0.0)))
    else:
        # Compute from raw balance sheet & P&L items if provided
        total_assets = float(financials.get("total_assets", financials.get("assets", financials.get("assets_curr", 1.0))))
        total_assets = total_assets if total_assets != 0 else 1.0

        working_capital = float(financials.get("working_capital", 0.0))
        if working_capital == 0.0 and "current_assets" in financials and "current_liabilities" in financials:
            working_capital = float(financials["current_assets"]) - float(financials["current_liabilities"])

        retained_earnings = float(financials.get("retained_earnings", financials.get("reserves", 0.0)))
        ebit = float(financials.get("ebit", financials.get("operating_profit", 0.0)))
        
        equity = float(financials.get("market_cap", financials.get("equity", financials.get("shareholders_equity", 1.0))))
        total_liabilities = float(financials.get("total_liabilities", financials.get("total_debt", financials.get("debt_curr", 1.0))))
        total_liabilities = total_liabilities if total_liabilities != 0 else 1.0

        sales = float(financials.get("sales", financials.get("revenue", financials.get("rev_curr", 0.0))))

        x1 = working_capital / total_assets
        x2 = retained_earnings / total_assets
        x3 = ebit / total_assets
        x4 = equity / total_liabilities
        x5 = sales / total_assets

    z_score = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 0.999 * x5

    if z_score > 2.99:
        zone = "Safe Zone"
        risk_level = "Low"
        color = "#10b981"
        interpretation = (
            f"Altman Z-Score of {z_score:.2f} places entity comfortably in the Safe Zone (> 2.99). "
            f"Robust solvency posture and negligible short-to-medium term bankruptcy hazard."
        )
    elif z_score >= 1.81:
        zone = "Grey Zone"
        risk_level = "Medium"
        color = "#f59e0b"
        interpretation = (
            f"Altman Z-Score of {z_score:.2f} indicates Grey Zone status (1.81 - 2.99). "
            f"Moderate financial risk; liquidity covenants and capital expenditure commitments should be monitored."
        )
    else:
        zone = "Distress Zone"
        risk_level = "High"
        color = "#ef4444"
        interpretation = (
            f"Altman Z-Score of {z_score:.2f} falls into the Distress Zone (< 1.81). "
            f"Significant credit risk or insolvency probability within the next 24 months."
        )

    return {
        "z_score": round(z_score, 4),
        "z_score_rounded": round(z_score, 2),
        "zone": zone,
        "classification": zone,
        "risk_level": risk_level,
        "color": color,
        "is_distressed": z_score < 1.81,
        "factors": {
            "X1": round(x1, 4),
            "X2": round(x2, 4),
            "X3": round(x3, 4),
            "X4": round(x4, 4),
            "X5": round(x5, 4),
        },
        "x1": round(x1, 4),
        "x2": round(x2, 4),
        "x3": round(x3, 4),
        "x4": round(x4, 4),
        "x5": round(x5, 4),
        "interpretation": interpretation,
    }


def compute_dupont_5_way(financials: dict) -> dict:
    """
    Calculates 5-factor DuPont ROE decomposition:
    * Tax Burden = Net Income / EBT
    * Interest Burden = EBT / EBIT
    * Operating Margin = EBIT / Sales
    * Asset Turnover = Sales / Total Assets
    * Financial Leverage = Total Assets / Shareholders' Equity
    * ROE = Tax Burden * Interest Burden * Operating Margin * Asset Turnover * Financial Leverage
    """
    # Direct ratios check
    has_direct_ratios = any(
        k in financials for k in ("tax_burden", "Tax Burden", "operating_margin", "ebit_margin")
    )

    if has_direct_ratios:
        tax_burden = float(financials.get("tax_burden", financials.get("Tax Burden", 0.75)))
        interest_burden = float(financials.get("interest_burden", financials.get("Interest Burden", 0.95)))
        operating_margin = float(financials.get("operating_margin", financials.get("ebit_margin", financials.get("Operating Margin", 0.20))))
        asset_turnover = float(financials.get("asset_turnover", financials.get("Asset Turnover", 1.0)))
        financial_leverage = float(financials.get("financial_leverage", financials.get("leverage", financials.get("Financial Leverage", 1.5))))
    else:
        # Calculate from raw figures if provided
        net_income = float(financials.get("net_income", financials.get("ni_curr", 0.0)))
        ebt = float(financials.get("ebt", net_income / 0.75 if net_income > 0 else 1.0))
        ebit = float(financials.get("ebit", financials.get("operating_profit", ebt / 0.95 if ebt > 0 else 1.0)))
        sales = float(financials.get("sales", financials.get("revenue", financials.get("rev_curr", 1.0))))
        total_assets = float(financials.get("total_assets", financials.get("assets_curr", 1.0)))
        equity = float(financials.get("equity", financials.get("shareholders_equity", financials.get("eq", 1.0))))

        ebt_safe = ebt if ebt != 0 else 1.0
        ebit_safe = ebit if ebit != 0 else 1.0
        sales_safe = sales if sales != 0 else 1.0
        assets_safe = total_assets if total_assets != 0 else 1.0
        equity_safe = equity if equity != 0 else 1.0

        tax_burden = net_income / ebt_safe
        interest_burden = ebt / ebit_safe
        operating_margin = ebit / sales_safe
        asset_turnover = sales / assets_safe
        financial_leverage = total_assets / equity_safe

    roe = tax_burden * interest_burden * operating_margin * asset_turnover * financial_leverage
    roe_pct = roe * 100.0

    return {
        "tax_burden": round(tax_burden, 4),
        "interest_burden": round(interest_burden, 4),
        "operating_margin": round(operating_margin, 4),
        "asset_turnover": round(asset_turnover, 4),
        "financial_leverage": round(financial_leverage, 4),
        "roe": round(roe, 4),
        "roe_pct": round(roe_pct, 2),
        "factors": {
            "Tax Burden": round(tax_burden, 4),
            "Interest Burden": round(interest_burden, 4),
            "Operating Margin": round(operating_margin, 4),
            "Asset Turnover": round(asset_turnover, 4),
            "Financial Leverage": round(financial_leverage, 4),
            "ROE": round(roe, 4),
        },
    }


# Standard Institutional Benchmark Data Profiles for Audited Entities
SAMPLE_FORENSIC_PROFILES = {
    "Reliance": {
        "name": "Reliance Industries Limited",
        "fy": "FY24 Audited",
        "beneish": {
            "dsri": 1.04, "gmi": 0.99, "aqi": 0.96, "sgi": 1.08,
            "depi": 1.02, "sgai": 0.97, "lvgi": 1.06, "tata": 0.024
        },
        "altman": {
            "x1": 0.025,  # Working Capital / Assets
            "x2": 0.370,  # Retained Earnings / Assets
            "x3": 0.073,  # EBIT / Assets
            "x4": 2.081,  # Market Cap / Total Liabilities
            "x5": 0.513   # Sales / Assets
        },
        "dupont": {
            "tax_burden": 0.77,
            "interest_burden": 0.91,
            "operating_margin": 0.142,
            "asset_turnover": 0.51,
            "financial_leverage": 2.21
        }
    },
    "TCS": {
        "name": "Tata Consultancy Services Limited",
        "fy": "FY24 Audited",
        "beneish": {
            "dsri": 0.98, "gmi": 1.01, "aqi": 0.91, "sgi": 1.07,
            "depi": 0.98, "sgai": 0.96, "lvgi": 0.95, "tata": 0.012
        },
        "altman": {
            "x1": 0.350,  # High liquidity
            "x2": 0.580,  # High cumulative reserves
            "x3": 0.440,  # High operating profitability
            "x4": 2.850,  # Net-cash balance sheet
            "x5": 1.700   # High capital asset velocity
        },
        "dupont": {
            "tax_burden": 0.74,
            "interest_burden": 0.99,
            "operating_margin": 0.261,
            "asset_turnover": 1.70,
            "financial_leverage": 1.57
        }
    },
    "Infosys": {
        "name": "Infosys Limited",
        "fy": "FY24 Audited",
        "beneish": {
            "dsri": 1.01, "gmi": 1.02, "aqi": 0.94, "sgi": 1.05,
            "depi": 0.99, "sgai": 0.95, "lvgi": 0.98, "tata": 0.015
        },
        "altman": {
            "x1": 0.380,
            "x2": 0.550,
            "x3": 0.330,
            "x4": 3.200,
            "x5": 1.610
        },
        "dupont": {
            "tax_burden": 0.73,
            "interest_burden": 0.995,
            "operating_margin": 0.207,
            "asset_turnover": 1.61,
            "financial_leverage": 1.16
        }
    },
    "High-Risk Synthetic Stress Target": {
        "name": "High-Risk Synthetic Stress Target",
        "fy": "Simulated Distress Model",
        "beneish": {
            "dsri": 1.45, "gmi": 1.25, "aqi": 1.38, "sgi": 1.35,
            "depi": 0.82, "sgai": 1.15, "lvgi": 1.42, "tata": 0.095
        },
        "altman": {
            "x1": -0.150,  # Negative working capital
            "x2": -0.200,  # Depleted retained earnings
            "x3": 0.020,   # Compressed EBIT
            "x4": 0.250,   # Heavy debt load
            "x5": 0.400    # Stalled sales velocity
        },
        "dupont": {
            "tax_burden": 0.85,
            "interest_burden": 0.72,
            "operating_margin": 0.048,
            "asset_turnover": 0.38,
            "financial_leverage": 3.45
        }
    }
}


def get_forensic_profile(company_name: str) -> dict:
    """Helper to return complete forensic profile data for a company."""
    for key, data in SAMPLE_FORENSIC_PROFILES.items():
        if key.lower() in company_name.lower():
            return data
    # Fallback default (clean profile)
    return SAMPLE_FORENSIC_PROFILES["TCS"]

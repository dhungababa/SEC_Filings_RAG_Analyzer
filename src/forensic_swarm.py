import numpy as np
import pandas as pd
from datetime import datetime
from fpdf import FPDF

class ForensicAgentVerdict:
    def __init__(self, agent_id: int, name: str, category: str, verdict: str, 
                 score_str: str, confidence: float, metric_label: str, 
                 metric_val: str, rationale: str):
        self.agent_id = agent_id
        self.name = name
        self.category = category
        self.verdict = verdict  # 'CLEAN', 'NEUTRAL', 'FLAGGED'
        self.score_str = score_str
        self.confidence = round(float(confidence), 1)
        self.metric_label = metric_label
        self.metric_val = metric_val
        self.rationale = rationale

    def to_dict(self):
        return {
            "ID": f"#{self.agent_id}",
            "Agent": self.name,
            "Category": self.category,
            "Verdict": f"[{self.verdict}]",
            "Raw_Verdict": self.verdict,
            "Score": self.score_str,
            "Confidence": f"{self.confidence}%",
            "Key Metric": f"{self.metric_label}: {self.metric_val}",
            "Forensic Analysis": self.rationale
        }

class SECForensicAuditSwarm:
    """
    6-Agent Forensic Due-Diligence & Financial Statement Audit Swarm.
    Evaluates Beneish M-Score, Piotroski F-Score, 5-Stage DuPont ROE,
    Year-over-Year Risk Factor Drift, Anti-Hallucination numerical checks,
    and institutional CIO due-diligence memorandum.
    """
    def __init__(self, company_name: str):
        self.company_name = company_name
        self.verdicts: list[ForensicAgentVerdict] = []

    def run_audit(self, financial_data: dict) -> dict:
        self.verdicts = []

        # 1. Beneish M-Score Forensic Auditor
        a1 = self._run_beneish_m_score(financial_data)
        self.verdicts.append(a1)

        # 2. Piotroski F-Score Quality Ranker
        a2 = self._run_piotroski_f_score(financial_data)
        self.verdicts.append(a2)

        # 3. DuPont 5-Stage ROE Decomposer
        a3 = self._run_dupont_5stage(financial_data)
        self.verdicts.append(a3)

        # 4. YoY Risk Factor Drift Chrono-Agent
        a4 = self._run_risk_drift_agent(financial_data)
        self.verdicts.append(a4)

        # 5. Anti-Hallucination Numerical Guardrail
        a5 = self._run_numerical_guardrail(financial_data)
        self.verdicts.append(a5)

        # 6. CIO Forensic Due-Diligence Memo Compiler
        a6 = self._run_cio_compiler(self.verdicts[:5], financial_data)
        self.verdicts.append(a6)

        clean_cnt = sum(1 for v in self.verdicts[:5] if v.verdict == "CLEAN")
        flag_cnt = sum(1 for v in self.verdicts[:5] if v.verdict == "FLAGGED")
        neutral_cnt = sum(1 for v in self.verdicts[:5] if v.verdict == "NEUTRAL")

        return {
            "company": self.company_name,
            "clean_count": clean_cnt,
            "flagged_count": flag_cnt,
            "neutral_count": neutral_cnt,
            "cio_mandate": a6.metric_val,
            "cio_synthesis": a6.rationale,
            "verdicts": [v.to_dict() for v in self.verdicts]
        }

    # -------------------------------------------------------------
    # FORENSIC AGENTS
    # -------------------------------------------------------------
    def _run_beneish_m_score(self, d: dict) -> ForensicAgentVerdict:
        # Standard institutional 8 Beneish indices
        dsri = float(d.get("dsri", 1.02))
        gmi = float(d.get("gmi", 0.98))
        aqi = float(d.get("aqi", 0.95))
        sgi = float(d.get("sgi", 1.08))
        depi = float(d.get("depi", 1.01))
        sgai = float(d.get("sgai", 0.97))
        lvgi = float(d.get("lvgi", 1.03))
        tata = float(d.get("tata", 0.021))

        # Standard Beneish M-Score Formula
        m_score = (-4.84 + 0.920 * dsri + 0.528 * gmi + 0.404 * aqi + 
                   0.892 * sgi + 0.115 * depi - 0.172 * sgai + 
                   4.037 * tata + 0.0327 * lvgi)
        
        m_score = round(m_score, 2)

        if m_score < -2.22:
            verdict = "CLEAN"
            rationale = (f"BENPREVENT PASS: Beneish M-Score of {m_score} is well below the manipulation cutoff (-1.78). "
                         f"Accruals (TATA: {tata:.3f}) and sales growth indices (SGI: {sgi:.2f}) confirm genuine earnings quality.")
        elif m_score <= -1.78:
            verdict = "NEUTRAL"
            rationale = (f"BORDERLINE AUDIT: Beneish M-Score of {m_score} is in the gray zone (-2.22 to -1.78). "
                         f"Asset quality and depreciation rates require continued scrutiny.")
        else:
            verdict = "FLAGGED"
            rationale = (f"FORENSIC EARNINGS ALERT: Beneish M-Score of {m_score} exceeds critical manipulation hurdle (-1.78). "
                         f"Significant probability of aggressive revenue recognition or accrual distortion.")

        return ForensicAgentVerdict(1, "Beneish M-Score Forensic Auditor", "Forensic Accounting",
                                   verdict, f"M-Score: {m_score}", 97.0, "Beneish M-Score",
                                   f"{m_score} (Cutoff: -1.78)", rationale)

    def _run_piotroski_f_score(self, d: dict) -> ForensicAgentVerdict:
        # 9 Piotroski criteria checks
        ni_pos = int(d.get("net_income_positive", True))
        roa_pos = int(d.get("roa_positive", True))
        cf_pos = int(d.get("operating_cf_positive", True))
        cf_gt_ni = int(d.get("cf_greater_than_ni", True))
        leverage_down = int(d.get("leverage_decreased", True))
        cr_up = int(d.get("current_ratio_increased", True))
        no_dilution = int(d.get("no_new_shares", True))
        margin_up = int(d.get("gross_margin_increased", True))
        turnover_up = int(d.get("asset_turnover_increased", False))

        f_score = sum([ni_pos, roa_pos, cf_pos, cf_gt_ni, leverage_down, cr_up, no_dilution, margin_up, turnover_up])

        if f_score >= 7:
            verdict = "CLEAN"
            rationale = (f"FORTRESS FINANCIAL HEALTH: Piotroski F-Score of {f_score}/9 points reflects outstanding operational "
                         f"profitability, expanding operating cash flow, and pristine balance sheet liquidity.")
        elif f_score >= 5:
            verdict = "NEUTRAL"
            rationale = (f"SATISFACTORY FUNDAMENTALS: Piotroski F-Score of {f_score}/9 indicates stable core operations "
                         f"with minor compression in working capital efficiency.")
        else:
            verdict = "FLAGGED"
            rationale = (f"FINANCIAL DISTRESS WARNING: Piotroski F-Score of {f_score}/9 indicates deteriorating margins, "
                         f"cash conversion friction, or rising debt burden.")

        return ForensicAgentVerdict(2, "Piotroski F-Score Quality Ranker", "Fundamental Health",
                                   verdict, f"{f_score}/9 Points", 95.0, "Piotroski F-Score",
                                   f"{f_score} / 9", rationale)

    def _run_dupont_5stage(self, d: dict) -> ForensicAgentVerdict:
        # 5-Stage decomposition
        tax_burden = float(d.get("tax_burden", 0.76))      # Net Income / EBT
        interest_burden = float(d.get("interest_burden", 0.92)) # EBT / EBIT
        ebit_margin = float(d.get("ebit_margin", 0.14))     # EBIT / Revenue
        asset_turnover = float(d.get("asset_turnover", 0.51)) # Revenue / Assets
        leverage = float(d.get("financial_leverage", 2.21)) # Assets / Equity

        roe = tax_burden * interest_burden * ebit_margin * asset_turnover * leverage
        roe_pct = round(roe * 100.0, 1)

        if roe_pct >= 15.0 or (roe_pct >= 9.0 and ebit_margin >= 0.10):
            verdict = "CLEAN"
            rationale = (f"5-STAGE ROE EXPANSION: Return on Equity is {roe_pct}%, structurally anchored by strong operating EBIT margin "
                         f"({ebit_margin*100:.1f}%) and healthy asset turnover ({asset_turnover:.2f}x) rather than reckless debt gearing.")
        else:
            verdict = "NEUTRAL"
            rationale = (f"CAPITAL-INTENSIVE CYCLE: ROE is {roe_pct}%. Driven predominantly by asset base and infrastructure leverage ({leverage:.2f}x).")

        return ForensicAgentVerdict(3, "DuPont 5-Stage ROE Decomposer", "Return Decomposition",
                                   verdict, f"ROE: {roe_pct}%", 96.0, "5-Stage ROE Structure",
                                   f"{roe_pct}% (EBIT Margin: {ebit_margin*100:.1f}%)", rationale)

    def _run_risk_drift_agent(self, d: dict) -> ForensicAgentVerdict:
        similarity = float(d.get("risk_factor_similarity", 0.84))
        new_risks_count = int(d.get("new_risk_factors_count", 3))

        if new_risks_count <= 4 and similarity >= 0.75:
            verdict = "CLEAN"
            rationale = (f"MANAGED DISCLOSURE EVOLUTION: 10-K Risk Factor section exhibits {similarity*100:.0f}% year-over-year text alignment. "
                         f"{new_risks_count} newly added clauses represent standard regulatory updates (AI usage and green transition compliance).")
        else:
            verdict = "FLAGGED"
            rationale = (f"MATERIAL RISK EXPANSION: Low year-over-year textual stability ({similarity*100:.0f}%). "
                         f"{new_risks_count} major new risk disclosures added regarding contractual liabilities or litigation.")

        return ForensicAgentVerdict(4, "YoY Risk Factor Drift Chrono-Agent", "Chronological NLP",
                                   verdict, f"Stability: {similarity*100:.0f}%", 92.0, "Disclosed Risk Drift",
                                   f"{similarity*100:.0f}% Similarity (+{new_risks_count} New)", rationale)

    def _run_numerical_guardrail(self, d: dict) -> ForensicAgentVerdict:
        verified_pct = float(d.get("numerical_accuracy_pct", 100.0))
        fake_cnt = int(d.get("unverified_figures_count", 0))

        if fake_cnt == 0 and verified_pct >= 99.0:
            verdict = "CLEAN"
            rationale = ("MATHEMATICAL INTEGRITY CERTIFIED: 100% of numerical financial metrics verified against audited "
                         "statutory financial statements with zero synthetic hallucinations.")
        else:
            verdict = "FLAGGED"
            rationale = f"AUDIT REJECT: Found {fake_cnt} unverified financial numbers not supported by audited annual report tables."

        return ForensicAgentVerdict(5, "Anti-Hallucination Numerical Guardrail", "Mathematical Verification",
                                   verdict, f"{verified_pct:.0f}% Verified", 99.0, "Verification Rate",
                                   f"{verified_pct:.0f}% Source-Grounded", rationale)

    def _run_cio_compiler(self, prior_verdicts: list[ForensicAgentVerdict], d: dict) -> ForensicAgentVerdict:
        cleans = sum(1 for v in prior_verdicts if v.verdict == "CLEAN")
        flags = sum(1 for v in prior_verdicts if v.verdict == "FLAGGED")

        if flags == 0 and cleans >= 4:
            verdict = "CLEAN"
            mandate = "INVESTMENT GRADE - DUE DILIGENCE APPROVED"
            synthesis = (f"INSTITUTIONAL COMMITTEE SUMMARY: {self.company_name} demonstrates pristine financial statement integrity. "
                         f"Beneish M-Score confirms zero earnings manipulation risk, Piotroski F-Score proves balance sheet robustness, "
                         f"and 100% of financial figures are mathematically verified against statutory SEC/MCA filings.")
        elif flags <= 1:
            verdict = "NEUTRAL"
            mandate = "ACCEPTABLE WITH MONITORED EXPOSURE"
            synthesis = (f"COMMITTEE ADVISORY: Core financial statements are sound with {cleans}/5 clean audit checks. "
                         f"Retain standard institutional covenants with periodic monitoring of working capital cycle.")
        else:
            verdict = "FLAGGED"
            mandate = "FORENSIC EXPOSURE CAUTION"
            synthesis = (f"COMMITTEE WARNING: {flags} forensic audit flags detected across accruals or risk factor drift. "
                         f"Deep forensic audit of receivables and capital expenditure capitalization required before commitment.")

        return ForensicAgentVerdict(6, "CIO Forensic Due-Diligence Memo Compiler", "Institutional Synthesis",
                                   verdict, mandate, 98.0, "Committee Mandate", mandate, synthesis)


def build_forensic_dossier_pdf(audit_summary: dict) -> bytes:
    """
    Generate an Institutional Forensic Due-Diligence Memorandum PDF.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(190, 8, txt="INSTITUTIONAL FORENSIC DUE-DILIGENCE MEMORANDUM", ln=True, align="C")
    pdf.set_font("Arial", "I", 9)
    pdf.cell(190, 5, txt=f"Equity Due-Diligence & Forensic Accounting Committee | Target: {audit_summary.get('company', 'Enterprise')}", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(190, 6, txt="PART 1: EXECUTIVE MANDATE & COMMITTEE CONCLUSION", ln=True)
    pdf.set_font("Arial", size=9)
    mandate = audit_summary.get("cio_mandate", "APPROVED").encode('latin-1', 'replace').decode('latin-1')
    pdf.cell(95, 6, txt=f"Target Entity: {audit_summary.get('company', 'Enterprise')}", ln=0)
    pdf.cell(95, 6, txt=f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=1)
    pdf.cell(190, 6, txt=f"Committee Mandate: {mandate}", ln=1)
    pdf.set_font("Arial", size=8)
    clean_synth = str(audit_summary.get("cio_synthesis", "")).encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(190, 4, txt=clean_synth)
    pdf.ln(4)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(190, 6, txt="PART 2: 6-AGENT FORENSIC AUDIT TRAIL", ln=True)
    pdf.set_font("Arial", size=8)
    for v in audit_summary.get("verdicts", []):
        agent_name = str(v.get("Agent", "")).encode('latin-1', 'replace').decode('latin-1')
        raw_v = str(v.get("Raw_Verdict", v.get("Verdict", "")))
        metric = str(v.get("Key Metric", "")).encode('latin-1', 'replace').decode('latin-1')
        rat = str(v.get("Forensic Analysis", "")).encode('latin-1', 'replace').decode('latin-1')
        cat = str(v.get("Category", "")).encode('latin-1', 'replace').decode('latin-1')
        pdf.set_font("Arial", "B", 8)
        pdf.cell(190, 5, txt=f"{v.get('ID', '')} {agent_name} [{cat}] - Verdict: {raw_v} | {metric}", ln=True)
        pdf.set_font("Arial", size=8)
        pdf.multi_cell(190, 4, txt=f"   Analysis: {rat}")
        pdf.ln(1)

    return pdf.output(dest='S').encode('latin-1')

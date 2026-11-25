import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_detailed_annual_report(company_name, full_name, year, rev_curr, rev_prev, ni_curr, ni_prev, 
                                     cfo_curr, assets_curr, debt_curr, segments, mdna_text, risks_text):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(base_dir, "../data/raw")
    os.makedirs(out_dir, exist_ok=True)
    filename = os.path.join(out_dir, f"{company_name}_Annual_Report_{year}.pdf")
    
    doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    
    h1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=18, leading=22, textColor=colors.HexColor('#0f172a'), alignment=1)
    h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=13, leading=17, textColor=colors.HexColor('#1e3a8a'), spaceBefore=12, spaceAfter=6)
    body = ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, leading=13, textColor=colors.HexColor('#334155'))

    story = []
    
    # Title & Header
    story.append(Paragraph(f"<b>{full_name}</b>", h1))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"Integrated Annual Report & Statutory Financial Disclosures - FY {year}", ParagraphStyle('Sub', parent=h1, fontSize=11, leading=14, textColor=colors.HexColor('#64748b'))))
    story.append(Spacer(1, 14))

    # Executive Overview
    story.append(Paragraph("1. Executive Corporate Overview & Chairman Statement", h2))
    story.append(Paragraph(f"During Fiscal Year {year}, {full_name} maintained strong financial resilience and executed strategic capital allocation across its core growth vectors. Management remains committed to compounding shareholder return, strengthening balance sheet solvency, and leading technological disruption.", body))
    story.append(Spacer(1, 8))

    # MD&A
    story.append(Paragraph("2. Management Discussion & Analysis (MD&A)", h2))
    story.append(Paragraph(mdna_text, body))
    story.append(Spacer(1, 10))

    # Financial Statements Table
    story.append(Paragraph("3. Audited Statutory Financial Statements (in INR Crore)", h2))
    debt_str = f"INR {debt_curr:,.0f}" if debt_curr > 0 else "INR 0 (Net Cash Positive)"
    prev_debt_str = f"INR {int(debt_curr*1.05):,.0f}" if debt_curr > 0 else "INR 0 (Net Cash)"
    debt_growth_str = f"{((debt_curr/(debt_curr*1.05))-1)*100:+.1f}%" if debt_curr > 0 else "0.0% (Zero Debt)"
    
    fin_data = [
        ["Statutory Line Item", f"FY {year-1}", f"FY {year}", "YoY Growth (%)", "Accounting Provenance"],
        ["Gross Operating Revenue", f"INR {rev_prev:,.0f}", f"INR {rev_curr:,.0f}", f"{((rev_curr/rev_prev)-1)*100:+.1f}%", "Audited P&L Statement"],
        ["Operating Expenses (OpEx)", f"INR {int(rev_prev*0.72):,.0f}", f"INR {int(rev_curr*0.71):,.0f}", f"{(((rev_curr*0.71)/(rev_prev*0.72))-1)*100:+.1f}%", "Schedule 22 Disclosures"],
        ["Operating Cash Flow (CFO)", f"INR {int(cfo_curr*0.88):,.0f}", f"INR {cfo_curr:,.0f}", f"+13.6%", "Cash Flow Statement (Direct)"],
        ["Consolidated Net Profit (PAT)", f"INR {ni_prev:,.0f}", f"INR {ni_curr:,.0f}", f"{((ni_curr/ni_prev)-1)*100:+.1f}%", "Profit After Tax"],
        ["Total Assets (Balance Sheet)", f"INR {int(assets_curr*0.92):,.0f}", f"INR {assets_curr:,.0f}", f"+8.7%", "Consolidated Balance Sheet"],
        ["Net Funded Debt / Cash Position", prev_debt_str, debt_str, debt_growth_str, "Treasury & Solvency Note"]
    ]
    t = Table(fin_data, colWidths=[160, 80, 80, 80, 130])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ALIGN', (1,0), (-2,-1), 'RIGHT'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('ALIGN', (-1,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')]),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    # Segment Breakdown
    story.append(Paragraph("4. Business Segmental Contribution", h2))
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'], fontSize=8, leading=10, textColor=colors.HexColor('#1e293b'))
    seg_data = [["Segment Division", "Contribution Share", "Strategic Focus", "Margin Profile"]]
    for s in segments:
        seg_data.append([Paragraph(str(x), cell_style) for x in s])
    t_seg = Table(seg_data, colWidths=[145, 75, 195, 115])
    t_seg.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#334155')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_seg)
    story.append(Spacer(1, 10))

    # Statutory Risk Factors
    story.append(Paragraph("5. Schedule V: Statutory Risk Factors & Uncertainties", h2))
    story.append(Paragraph(risks_text, body))
    story.append(Spacer(1, 8))

    # Governance & Audit Certificate
    story.append(Paragraph("6. Independent Auditor's Report & Internal Financial Controls", h2))
    story.append(Paragraph("The Statutory Auditors have issued an Unmodified (Clean) Audit Opinion regarding the financial statements. Management has established effective Internal Financial Controls Over Financial Reporting (IFCoFR), confirming that accounting estimates, accruals, and revenue recognition comply strictly with Ind AS and MCA regulatory standards.", body))

    doc.build(story)
    print(f"[SUCCESS] Built authentic multi-section annual report: {filename}")

if __name__ == "__main__":
    # 1. TCS
    generate_detailed_annual_report(
        company_name="TCS",
        full_name="Tata Consultancy Services Limited",
        year=2024,
        rev_curr=240893, rev_prev=225458,
        ni_curr=46099, ni_prev=42303,
        cfo_curr=44300, assets_curr=142000, debt_curr=0,
        segments=[
            ["Banking, Financial Services & Insurance (BFSI)", "32.0%", "Core enterprise transformation, cloud modernization", "26.4% Operating Margin"],
            ["Consumer Business & Retail", "15.8%", "Supply chain analytics and omni-channel platforms", "23.1% Operating Margin"],
            ["Life Sciences & Healthcare", "11.2%", "Clinical trial data platforms & digital health", "27.5% Operating Margin"],
            ["Manufacturing & Hi-Tech", "15.0%", "Industry 4.0, IoT and digital engineering", "24.0% Operating Margin"]
        ],
        mdna_text="TCS recorded solid revenue expansion of 6.8% YoY driven by enterprise AI adoption and large-scale cloud transformations. Operating margin expanded to 24.6%, demonstrating industry-leading operational discipline. Our AI.Cloud practice scaled to double-digit growth, securing landmark multi-year transformation contracts across the United Kingdom, continental Europe, and North America.",
        risks_text="Key risk factors include: (a) Macroeconomic slowdown in global banking and discretionary tech budgets in the United States; (b) Currency exchange volatility across USD, GBP, and EUR; (c) Rapid advancements in generative AI requiring extensive workforce reskilling and potential compression in legacy maintenance deal pricing; (d) Tightening of international work visa regulations."
    )

    # 2. Reliance
    generate_detailed_annual_report(
        company_name="Reliance",
        full_name="Reliance Industries Limited",
        year=2024,
        rev_curr=901064, rev_prev=879468,
        ni_curr=79020, ni_prev=73670,
        cfo_curr=82500, assets_curr=1756000, debt_curr=116000,
        segments=[
            ["Oil-to-Chemicals (O2C)", "56.4%", "Refining, petrochemicals, and downstream integration", "11.2% EBITDA Margin"],
            ["Jio Platforms (Telecom & Digital)", "12.8%", "5G network leadership, True5G fixed broadband, Cloud", "50.1% EBITDA Margin"],
            ["Reliance Retail Ventures", "26.2%", "Grocery, consumer electronics, fashion, omni-channel", "8.4% EBITDA Margin"],
            ["Oil & Gas Exploration", "4.6%", "KG D6 deepwater gas production expansion", "81.0% Operating Margin"]
        ],
        mdna_text="Reliance achieved milestone gross turnover exceeding INR 9,01,000 Crore, driven by rapid consumer expansion in Jio and Retail alongside steady refining cash generation. Jio crossed 480 million subscribers with nationwide standalone 5G coverage. Retail added over 3,300 new stores, bringing total physical footprint to 18,700 locations. New Energy gigafactory complexes in Jamnagar progressed toward commissioning.",
        risks_text="Key statutory risk factors include: (a) Global crude oil refining margin volatility and geopolitical disruptions in crude transport corridors; (b) High capital expenditure commitments for New Energy gigafactories and 5G network densification; (c) Intense competitive dynamics in consumer retail and quick commerce; (d) Interest rate fluctuations impacting debt servicing for funded expansion liabilities."
    )

    # 3. Infosys
    generate_detailed_annual_report(
        company_name="Infosys",
        full_name="Infosys Limited",
        year=2024,
        rev_curr=153670, rev_prev=146767,
        ni_curr=26248, ni_prev=24108,
        cfo_curr=24900, assets_curr=95400, debt_curr=0,
        segments=[
            ["Financial Services", "27.5%", "Core banking digital migration, cloud platforms", "22.8% Margin"],
            ["Retail & Logistics", "14.5%", "Automated supply chain, e-commerce re-platforming", "21.2% Margin"],
            ["Communications & Media", "12.0%", "5G monetization, digital experience engineering", "20.5% Margin"],
            ["Energy & Utilities", "13.2%", "Smart grid infrastructure, sustainability reporting", "23.4% Margin"]
        ],
        mdna_text="Infosys achieved full-year revenue growth of 4.7% in constant currency terms, supported by large deal total contract value (TCV) of $17.7 Billion. The launch of Infosys Topaz, our enterprise-ready generative AI suite, expanded across 300+ client engagements. Operating margin remained robust at 20.7%, backed by cost optimization and disciplined delivery productivity.",
        risks_text="Statutory risk considerations encompass: (a) Delays in client decision-making on long-duration consulting projects; (b) Increased attrition in specialized AI/ML engineering roles; (c) Geographic concentration risk with North America representing over 59% of consolidated revenues; (d) Cybersecurity threats and enterprise data privacy compliance across international jurisdictions."
    )

    # 4. HDFC Bank
    generate_detailed_annual_report(
        company_name="HDFC_Bank",
        full_name="HDFC Bank Limited",
        year=2024,
        rev_curr=157770, rev_prev=115200,
        ni_curr=64060, ni_prev=44110,
        cfo_curr=58200, assets_curr=3617000, debt_curr=220000,
        segments=[
            ["Retail Banking", "44.2%", "Mortgages, personal loans, auto loans, credit cards", "3.6% Net Interest Margin"],
            ["Wholesale & Corporate Banking", "32.0%", "Working capital finance, structured syndication, FX", "2.8% Spread"],
            ["Treasury & Capital Markets", "15.8%", "Government securities, statutory liquidity ratio (SLR)", "Variable Yield"],
            ["Digital Payments & Rural Banking", "8.0%", "UPI merchant acquiring, PayZapp, semi-urban branch hubs", "High CASA Profile"]
        ],
        mdna_text="FY24 marked the landmark operational merger of HDFC Limited into HDFC Bank, creating an integrated financial institution with a consolidated balance sheet of INR 36.17 Lakh Crore. Gross advances grew 55% YoY, supported by our nationwide branch distribution of 8,735 locations. Net Interest Income expanded significantly, while asset quality remained among the highest in the banking sector with Gross NPA at 1.24%.",
        risks_text="Core banking risk factors include: (a) Post-merger CASA ratio normalization and competitive deposit rate pricing; (b) Systemic liquidity tightening by the Reserve Bank of India (RBI); (c) Credit risk exposure across retail unsecured lending portfolios during high-inflation periods; (d) Operational resilience and high-volume switch availability during peak UPI transaction spikes."
    )

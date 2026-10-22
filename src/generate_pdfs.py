import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_annual_report(company_name, year, revenue, profit, risks, strategy):
    filename = f"../data/raw/{company_name}_Annual_Report_{year}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    heading_style = styles['Heading2']
    body_style = styles['Normal']
    
    story = []
    
    # Title Page
    story.append(Paragraph(f"{company_name} Limited", title_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Annual Report {year}", title_style))
    story.append(Spacer(1, 30))
    
    # MD&A
    story.append(Paragraph("Management Discussion & Analysis (MD&A)", heading_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Financial Year {year} was a period of significant growth for {company_name}. " + strategy, body_style))
    story.append(Spacer(1, 20))
    
    # Financial Statements (Tables)
    story.append(Paragraph("Financial Statements", heading_style))
    story.append(Spacer(1, 12))
    
    data = [
        ["Metric", f"FY {year-1} (Crores)", f"FY {year} (Crores)", "YoY Growth"],
        ["Total Revenue", f"₹ {int(revenue*0.8)}", f"₹ {revenue}", "25.0%"],
        ["Operating Expenses", f"₹ {int(revenue*0.6)}", f"₹ {int(revenue*0.7)}", "16.6%"],
        ["Net Profit", f"₹ {int(profit*0.75)}", f"₹ {profit}", "33.3%"]
    ]
    
    t = Table(data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))
    
    # Risk Factors
    story.append(Paragraph("Risk Factors", heading_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph(risks, body_style))
    
    doc.build(story)
    print(f"Generated synthetic PDF: {filename}")

if __name__ == "__main__":
    os.makedirs("../data/raw", exist_ok=True)
    
    # TCS
    generate_annual_report(
        company_name="TCS",
        year=2024,
        revenue=240893,
        profit=46099,
        risks="The primary risks include currency exchange rate fluctuations, stringent H-1B visa regulations in the US, and rapid shifts in AI adoption forcing continuous workforce reskilling.",
        strategy="We successfully scaled our GenAI initiatives and secured major digital transformation deals across the BFSI sector."
    )
    
    # Reliance
    generate_annual_report(
        company_name="Reliance",
        year=2024,
        revenue=901164,
        profit=69621,
        risks="Key risks include volatility in global crude oil prices, aggressive competition in the telecom sector affecting Jio's ARPU, and supply chain disruptions in retail.",
        strategy="Jio maintained market leadership in 5G rollout, while Reliance Retail expanded its footprint by 3,300 new stores."
    )

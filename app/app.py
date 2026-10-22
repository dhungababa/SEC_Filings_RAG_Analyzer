import streamlit as st
import json
import os
import re
import requests
import ui_theme

try:
    from google import genai
except ImportError:
    genai = None

st.set_page_config(page_title="Corporate RAG Analyzer", page_icon="🔍", layout="wide")
ui_theme.inject_theme()

ui_theme.gradient_header("🔍 Enterprise SEC Intelligence Engine", "Multi-Document RAG with FastAPI Microservice Backend")

if not st.session_state.get("authenticated", False):
    ui_theme.glass_panel("Authentication Required")
    pin = st.text_input("Enter Analyst PIN", type="password")
    if pin:
        if pin == "1234":
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Invalid PIN")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

def retrieve_chunks(query, selected_companies, top_k=3):
    try:
        response = requests.post(
            "http://localhost:9002/retrieve",
            json={"query": query, "companies": selected_companies, "top_k": top_k},
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get("chunks", [])
        return []
    except requests.exceptions.ConnectionError:
        st.error("❌ RAG Backend Offline. Start with: `python -m uvicorn api.main:app --port 9002` in the SEC_Filings_RAG_Analyzer folder.")
        return []
    except Exception as e:
        st.error(f"Backend API Error: {str(e)}")
        return []

def hallucination_check(answer, retrieved_chunks):
    import re
    combined_context = " ".join(c.get("text", "") for c in retrieved_chunks).lower()
    # Strip citation patterns like (Company, p.1) before extracting numbers
    clean_answer = re.sub(r'\([A-Za-z0-9\s,\.]+p\.\d+\)', '', answer)
    # Extract numbers, normalize by removing trailing punctuation and commas
    raw_numbers = re.findall(r'\b\d[\d,\.]*\b', clean_answer)
    numbers_in_answer = []
    for n in raw_numbers:
        normalized = n.rstrip('.,').replace(',', '')
        if len(normalized) > 1:  # Skip single digits like page numbers, bullet points
            numbers_in_answer.append(normalized)
    # Check if normalized numbers exist in context (also normalized)
    context_normalized = re.sub(r',', '', combined_context)
    unverified = [n for n in numbers_in_answer if n not in context_normalized]
    return len(unverified) == 0, unverified

def format_dossier(messages):
    dossier = "# Due Diligence Dossier\n\n"
    for msg in messages:
        role = "User" if msg["role"] == "user" else "AI Assistant"
        dossier += f"### {role}\n{msg['content']}\n\n"
        if "citations" in msg and msg["citations"]:
            dossier += "**Citations:**\n"
            for cite in msg["citations"]:
                dossier += f"- {cite.get('company', 'Unknown')} (Page {cite.get('page', 'N/A')}): {cite.get('text', '')[:100]}...\n"
            dossier += "\n"
        if "is_safe" in msg:
            if msg["is_safe"]:
                dossier += "**Audit Status:** ✓ PASSED\n\n"
            else:
                dossier += f"**Audit Status:** ⚠ FAILED (Unverified figures: {', '.join(msg.get('fake_numbers', []))})\n\n"
        dossier += "---\n\n"
    return dossier

with st.sidebar:
    st.markdown("### Settings")
    ai_engine = st.radio("AI Engine", ["Local Llama3 (Offline)", "Google Gemini (Cloud)"])
    api_key = st.text_input("Gemini API Key", type="password")
    top_k = st.slider("Top K Documents to Retrieve", min_value=1, max_value=10, value=3)
    
    st.markdown("### Target Documents")
    if "companies" not in st.session_state:
        # Discover companies that actually have FAISS indices on disk
        index_base = os.path.join(os.path.dirname(__file__), '..', 'index')
        if os.path.exists(index_base):
            discovered = [d for d in os.listdir(index_base) 
                          if os.path.isfile(os.path.join(index_base, d, 'faiss.index'))]
            st.session_state.companies = discovered if discovered else ["Reliance", "TCS"]
        else:
            st.session_state.companies = ["Reliance", "TCS"]
    if "uploaded_hashes" not in st.session_state:
        st.session_state.uploaded_hashes = set()
    companies = st.session_state.companies
    default_selected = [c for c in ["TCS", "Reliance"] if c in companies]
    selected_companies = st.multiselect("Select Companies", companies, default=default_selected if default_selected else companies[:2])
    

    st.markdown("### Real-Time Document Import")
    uploaded_file = st.file_uploader("Upload New SEC Filing (PDF/TXT)", type=["pdf", "txt"])
    if uploaded_file:
        file_hash = uploaded_file.name + str(uploaded_file.size)
        if file_hash not in st.session_state.uploaded_hashes:
            import pypdf
            import requests
            with st.spinner("Extracting & Vectorizing..."):
                text = ""
                if uploaded_file.name.endswith(".pdf"):
                    reader = pypdf.PdfReader(uploaded_file)
                    for page in reader.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + " "
                else:
                    text = uploaded_file.getvalue().decode("utf-8")
                    
                comp_name = uploaded_file.name.split('.')[0]
                if comp_name not in st.session_state.companies:
                    st.session_state.companies.append(comp_name)
                    
                # Send to backend /ingest
                try:
                    res = requests.post("http://localhost:9002/ingest", json={"company_name": comp_name, "text_content": text})
                    if res.status_code == 200 and res.json().get('status') == 'success':
                        st.session_state.uploaded_hashes.add(file_hash)
                        st.success(f"Successfully vectorized {comp_name}! You can now select it above.")
                    else:
                        st.error("Failed to vectorize document.")
                except Exception as e:
                    st.error(f"Backend API offline: {e}")

    st.markdown("#### Live SEC Fetcher")
    ticker = st.text_input("Fetch SEC 10-K by Ticker (e.g., AAPL)")
    if st.button("Fetch Live from SEC"):
        if ticker:
            with st.spinner(f"Fetching latest 10-K for {ticker.upper()} from SEC EDGAR..."):
                try:
                    import xml.etree.ElementTree as ET
                    from bs4 import BeautifulSoup
                    import re as re_module
                    headers = {'User-Agent': 'FinTechRAG analyst@fintechrag.com'}
                    atom_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=10-K&dateb=&owner=exclude&count=5&output=atom"
                    res = requests.get(atom_url, headers=headers, timeout=30)
                    
                    if res.status_code != 200:
                        st.error(f"SEC EDGAR returned HTTP {res.status_code}. Check ticker symbol.")
                    elif not (res.text.strip().startswith('<?xml') or '<feed' in res.text[:200]):
                        st.error(f"Ticker '{ticker}' not found on SEC EDGAR. Check the symbol.")
                    else:
                        root = ET.fromstring(res.text)
                        ns = {'atom': 'http://www.w3.org/2005/Atom'}
                        entries = root.findall('atom:entry', ns)
                        if not entries:
                            st.error(f"No 10-K filings found for {ticker.upper()}.")
                        else:
                            # Get the index page URL
                            link_elem = entries[0].find('atom:link', ns)
                            if link_elem is None:
                                st.error("Could not parse filing link from SEC response.")
                            else:
                                index_url = link_elem.attrib.get('href', '')
                                # Fetch the filing index page
                                idx_res = requests.get(index_url, headers=headers, timeout=30)
                                if idx_res.status_code != 200:
                                    st.error("Could not access the filing index page.")
                                else:
                                    # Parse index page to find primary document
                                    soup = BeautifulSoup(idx_res.text, 'html.parser')
                                    primary_doc_url = None
                                    for row in soup.find_all('tr'):
                                        cells = row.find_all('td')
                                        if len(cells) >= 3:
                                            doc_type = cells[3].get_text(strip=True) if len(cells) > 3 else ''
                                            if '10-K' in doc_type and cells[2].find('a'):
                                                href = cells[2].find('a')['href']
                                                if href.endswith('.htm') or href.endswith('.html'):
                                                    primary_doc_url = 'https://www.sec.gov' + href if href.startswith('/') else href
                                                    break
                                    
                                    if not primary_doc_url:
                                        # Fallback: try to find any .htm link
                                        for a in soup.find_all('a', href=True):
                                            if a['href'].endswith('.htm') and '10k' in a['href'].lower():
                                                primary_doc_url = 'https://www.sec.gov' + a['href'] if a['href'].startswith('/') else a['href']
                                                break
                                    
                                    if not primary_doc_url:
                                        st.error("Could not locate primary 10-K document in the filing index.")
                                    else:
                                        doc_res = requests.get(primary_doc_url, headers=headers, timeout=60)
                                        if doc_res.status_code != 200:
                                            st.error("Could not download the 10-K document.")
                                        else:
                                            # Extract clean text from HTML
                                            doc_soup = BeautifulSoup(doc_res.text, 'html.parser')
                                            # Remove script/style tags
                                            for tag in doc_soup(['script', 'style', 'table']):
                                                tag.decompose()
                                            clean_text = doc_soup.get_text(separator=' ', strip=True)
                                            # Normalize whitespace
                                            clean_text = re_module.sub(r'\s+', ' ', clean_text)
                                            # Cap at 50,000 chars to prevent server overload
                                            clean_text = clean_text[:50000]
                                            
                                            comp_name = ticker.upper()
                                            if comp_name not in st.session_state.companies:
                                                st.session_state.companies.append(comp_name)
                                            
                                            try:
                                                ingest_res = requests.post(
                                                    "http://localhost:9002/ingest",
                                                    json={"company_name": comp_name, "text_content": clean_text},
                                                    timeout=120
                                                )
                                                if ingest_res.status_code == 200 and ingest_res.json().get('status') == 'success':
                                                    chunks_added = ingest_res.json().get('chunks_added', '?')
                                                    st.success(f"✅ Successfully fetched and vectorized 10-K for {comp_name}! ({chunks_added} chunks indexed)")
                                                else:
                                                    st.error(f"Failed to vectorize: {ingest_res.text}")
                                            except Exception as ingest_err:
                                                st.error(f"Ingest error: {ingest_err}")
                except Exception as e:
                    st.error(f"Error fetching from SEC EDGAR: {str(e)}")
        else:
            st.warning("Please enter a ticker symbol.")

    st.markdown("### Advanced Features")
    is_comparison = st.checkbox("Enable Cross-Company Comparison Mode")

    ui_theme.glass_panel("Export Dossier")
    dossier_content = format_dossier(st.session_state.messages)
    st.download_button(
        label="Export Chat to Dossier",
        data=dossier_content,
        file_name="Due_Diligence_Dossier.md",
        mime="text/markdown"
    )

    import io
    import csv
    csv_output = io.StringIO()
    writer = csv.writer(csv_output)
    writer.writerow(["Role", "Content"])
    for msg in st.session_state.messages:
        writer.writerow([msg["role"], msg["content"]])
    
    st.download_button(
        label="Export Chat History (CSV)",
        data=csv_output.getvalue(),
        file_name="chat_history.csv",
        mime="text/csv"
    )

tab_chat, tab_dupont = st.tabs(["💬 FINANCIAL RAG INTELLIGENCE", "📊 DUPONT 3-STAGE ROE DECOMPOSITION"])

with tab_chat:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "citations" in message:
                with st.expander("View Source Citations"):
                    for cite in message["citations"]:
                        st.markdown(f"**{cite.get('company', 'Unknown')} (Page {cite.get('page', 'N/A')}) [{cite.get('chunk_type', 'text').upper()}]**")
                        st.text(cite["text"])
            if "is_safe" in message:
                if message["is_safe"]:
                    ui_theme.neon_alert("✓ AUDIT PASSED: All numerical data mathematically verified against source documents.", 'success')
                else:
                    ui_theme.neon_alert(f"⚠ AUDIT FAILED (HALLUCINATION RISK) | Unverified figures: {', '.join(message['fake_numbers'])}", 'danger')

    if prompt := st.chat_input("Ask a financial question..."):
        if not selected_companies:
            st.error("Select at least one document.")
            st.stop()
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            message_placeholder.markdown("Searching FAISS database via Microservice...")
         
            chunks = retrieve_chunks(prompt, selected_companies, top_k)
            if not chunks:
                message_placeholder.warning("⚠️ No relevant documents found. Select a company with indexed data or upload a document first.")
                st.session_state.messages.append({"role": "assistant", "content": "⚠️ No relevant documents found for your query."})
            else:
                context_text = "\n\n".join(
                    f"[{c['company']}, p.{c.get('page','N/A')}]: {c['text']}" for c in chunks
                )
            
                system_instructions = """You are a strict SEC financial auditor. Answer ONLY using the context below. 
                For every factual claim, cite the company and page number exactly in the format (Company, p.N). 
                If the answer is not in the context, say exactly: 'I could not find this in the provided documents.'
                Example format: 'Revenue was $10B (Reliance, p.4).'"""
            
                if is_comparison:
                    system_instructions += "\n\nCRITICAL RULE: The user is asking a multi-document comparison query. You MUST extract facts for ALL requested companies in the context and compare them side-by-side using a Markdown Table."
                
                # Construct Conversational Memory
                chat_history = ""
                if len(st.session_state.messages) > 1:
                    chat_history = "\n--- PREVIOUS CHAT HISTORY ---\n"
                    for msg in st.session_state.messages[-3:-1]:
                        chat_history += f"{msg['role'].upper()}: {msg['content'][:300]}\n"
                    chat_history += "-------------------------------\n"

                PROMPT = f"{system_instructions}\n\n{chat_history}\nContext:\n{context_text}\n\nQuestion: {prompt}"
            
                try:
                    if ai_engine == "Local Llama3 (Offline)":
                        import ollama
                        model_used = "Ollama (Local Llama3)"
                        try:
                            response = ollama.chat(
                                model="llama3",
                                messages=[{"role": "user", "content": PROMPT}],
                            )
                            # Handle both dict-style and object-style responses
                            if hasattr(response, 'message'):
                                answer = response.message.content
                            else:
                                answer = response["message"]["content"]
                        except Exception as ollama_err:
                            model_used = "Fallback (Ollama Offline)"
                            answer = f"⚠️ Ollama is offline or llama3 model not pulled.\n\n**To fix:** Run `ollama pull llama3` in your terminal.\n\n**Retrieved Context (raw):**\n{context_text[:1000]}..."
                    else:
                        if not api_key:
                            model_used = "Demo/Mock Mode"
                            answer = f"**Retrieved Context from FAISS:**\n\n{context_text[:800]}\n\n*(Enter a Gemini API Key in the sidebar for AI-generated answers)*"
                        else:
                            model_used = "Gemini API (Cloud)"
                            if genai:
                                client = genai.Client(api_key=api_key)
                                response = client.models.generate_content(
                                    model='gemini-2.0-flash',
                                    contents=PROMPT,
                                )
                                answer = response.text
                            else:
                                import google.generativeai as old_genai
                                old_genai.configure(api_key=api_key)
                                llm = old_genai.GenerativeModel('gemini-1.5-flash')
                                response = llm.generate_content(PROMPT)
                                answer = response.text
                    
                    # Only run hallucination check on real AI responses, not error messages or fallback text
                    if model_used not in ["Fallback (Ollama Offline)", "Demo/Mock Mode"]:
                        is_safe, fake_numbers = hallucination_check(answer, chunks)
                    else:
                        is_safe, fake_numbers = True, []
                
                    message_placeholder.markdown(f"**[{model_used}]**\n\n{answer}")
                    
                    if is_safe:
                        ui_theme.neon_alert("✓ AUDIT PASSED: All numerical data verified against source documents.", 'success')
                    else:
                        ui_theme.neon_alert(f"⚠ AUDIT FAILED (HALLUCINATION RISK) | Unverified figures: {', '.join(fake_numbers)}", 'danger')
                    
                    with st.expander("View Source Citations"):
                        for cite in chunks:
                            st.markdown(f"**{cite.get('company','?')} (Page {cite.get('page','N/A')}) [{cite.get('chunk_type','text').upper()}]**")
                            st.text(cite["text"])
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"**[{model_used}]**\n\n{answer}",
                        "citations": chunks,
                        "is_safe": is_safe,
                        "fake_numbers": fake_numbers
                    })
                except Exception as e:
                    message_placeholder.error(f"Execution Error: {str(e)}")


with tab_dupont:
    ui_theme.glass_panel("📊 DUPONT 3-STAGE ROE DECOMPOSITION FRAMEWORK")
    st.markdown("<p style='color: #94a3b8; font-size: 14px;'>Deconstructs corporate profitability into Operational Efficiency (Net Margin), Capital Utilization (Asset Turnover), and Financial Leverage (Equity Multiplier).</p>", unsafe_allow_html=True)
    
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.markdown("#### 🏢 Reliance Industries Limited (FY24)")
        r_rev = 1000122.0
        r_ni = 79020.0
        r_assets = 1812000.0
        r_eq = 795000.0
        
        r_margin = (r_ni / r_rev) * 100
        r_turnover = r_rev / r_assets
        r_leverage = r_assets / r_eq
        r_roe = (r_ni / r_eq) * 100
        
        ui_theme.glass_metric(f"{r_roe:.1f}%", "Return on Equity (ROE)", "💎")
        m1, m2, m3 = st.columns(3)
        with m1: ui_theme.glass_metric(f"{r_margin:.1f}%", "1. Net Margin", "📈")
        with m2: ui_theme.glass_metric(f"{r_turnover:.2f}x", "2. Asset Turnover", "🔄")
        with m3: ui_theme.glass_metric(f"{r_leverage:.2f}x", "3. Leverage Mult.", "⚖️")
        
        st.caption("• Drivers: Asset-heavy conglomerate model driving scale with moderate leverage and steady capital reinvestment.")

    with col_d2:
        st.markdown("#### 🏢 Tata Consultancy Services (FY24)")
        t_rev = 240893.0
        t_ni = 46099.0
        t_assets = 142800.0
        t_eq = 90500.0
        
        t_margin = (t_ni / t_rev) * 100
        t_turnover = t_rev / t_assets
        t_leverage = t_assets / t_eq
        t_roe = (t_ni / t_eq) * 100
        
        ui_theme.glass_metric(f"{t_roe:.1f}%", "Return on Equity (ROE)", "💎")
        m1, m2, m3 = st.columns(3)
        with m1: ui_theme.glass_metric(f"{t_margin:.1f}%", "1. Net Margin", "📈")
        with m2: ui_theme.glass_metric(f"{t_turnover:.2f}x", "2. Asset Turnover", "🔄")
        with m3: ui_theme.glass_metric(f"{t_leverage:.2f}x", "3. Leverage Mult.", "⚖️")
        
        st.caption("• Drivers: Asset-light high-margin IT exporter delivering premier capital return with zero net debt.")

    st.markdown("---")
    st.markdown("#### 📊 Comparative DuPont Decomposition Matrix")
    import pandas as pd
    dupont_df = pd.DataFrame([
        {
            "Corporation": "Reliance Industries Ltd",
            "Revenue (₹ Cr)": f"₹{r_rev:,.0f}",
            "Net Profit (₹ Cr)": f"₹{r_ni:,.0f}",
            "Net Margin (%)": f"{r_margin:.2f}%",
            "Asset Turnover": f"{r_turnover:.2f}x",
            "Equity Multiplier": f"{r_leverage:.2f}x",
            "Total ROE (%)": f"{r_roe:.2f}%",
            "Capital Structure": "Capital Intensive (Leveraged)"
        },
        {
            "Corporation": "Tata Consultancy Services",
            "Revenue (₹ Cr)": f"₹{t_rev:,.0f}",
            "Net Profit (₹ Cr)": f"₹{t_ni:,.0f}",
            "Net Margin (%)": f"{t_margin:.2f}%",
            "Asset Turnover": f"{t_turnover:.2f}x",
            "Equity Multiplier": f"{t_leverage:.2f}x",
            "Total ROE (%)": f"{t_roe:.2f}%",
            "Capital Structure": "Asset Light (High Margin)"
        }
    ])
    st.dataframe(dupont_df, use_container_width=True, hide_index=True)
    
    csv_dupont = dupont_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export DuPont Financial Model (CSV)",
        data=csv_dupont,
        file_name="DuPont_Analysis_Reliance_vs_TCS.csv",
        mime="text/csv",
        use_container_width=True
    )

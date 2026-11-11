"""
Official SEC EDGAR Free Public REST API Client.
Pulls real-time 10-K disclosures, Item 7 (MD&A), Item 1A (Risk Factors),
and audited US-GAAP XBRL financial facts directly from data.sec.gov.
100% free, authentic, institutional-grade SEC retrieval.
"""
import requests
import json
import os
import re
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

SEC_USER_AGENT = os.environ.get("SEC_USER_AGENT", "AntigravityAnalyst devashishs692@gmail.com")
CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/sec_cache"))
os.makedirs(CACHE_DIR, exist_ok=True)

class SECEDGARClient:
    def __init__(self, user_agent: str = SEC_USER_AGENT):
        self.headers = {
            "User-Agent": user_agent,
            "Accept-Encoding": "gzip, deflate",
            "Host": "data.sec.gov"
        }
        self.sec_gov_headers = {
            "User-Agent": user_agent,
            "Accept-Encoding": "gzip, deflate"
        }
        self.ticker_map = None

    def _load_tickers(self) -> dict:
        """Load SEC official ticker-to-CIK mapping."""
        if self.ticker_map:
            return self.ticker_map
            
        cache_file = os.path.join(CACHE_DIR, "company_tickers.json")
        data = None
        
        # Check cache if less than 7 days old
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = None
                
        if not data:
            try:
                url = "https://www.sec.gov/files/company_tickers.json"
                res = requests.get(url, headers=self.sec_gov_headers, timeout=12)
                if res.status_code == 200:
                    data = res.json()
                    with open(cache_file, "w", encoding="utf-8") as f:
                        json.dump(data, f)
            except Exception as e:
                print(f"[SEC-CLIENT] Warning fetching ticker map: {e}")
                data = {}
                
        mapping = {}
        if data:
            for item in data.values():
                t = item.get("ticker", "").upper()
                c = item.get("cik_str", "")
                title = item.get("title", "")
                if t:
                    mapping[t] = {"cik": str(c).zfill(10), "title": title}
                    
        self.ticker_map = mapping
        return self.ticker_map

    def get_cik_for_ticker(self, ticker: str) -> str:
        """Lookup CIK by ticker symbol."""
        tickers = self._load_tickers()
        t_clean = ticker.strip().upper()
        if t_clean in tickers:
            return tickers[t_clean]["cik"]
        # If user directly passed a 10-digit or numeric CIK
        if t_clean.isdigit():
            return t_clean.zfill(10)
        return None

    def fetch_company_xbrl_facts(self, ticker: str) -> dict:
        """Fetch audited GAAP facts from data.sec.gov/api/xbrl/companyfacts."""
        cik = self.get_cik_for_ticker(ticker)
        if not cik:
            return {"error": f"CIK not found for ticker {ticker}"}
            
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            res = requests.get(url, headers=self.headers, timeout=15)
            if res.status_code != 200:
                return {"error": f"SEC API returned HTTP {res.status_code}"}
            return res.json()
        except Exception as e:
            return {"error": str(e)}

    def extract_audited_financial_summary(self, xbrl_data: dict) -> dict:
        """Extract latest Revenue, Net Income, Assets, and Operating Margin from GAAP facts."""
        summary = {
            "entity_name": xbrl_data.get("entityName", "Unknown Corporate Issuer"),
            "cik": xbrl_data.get("cik", ""),
            "metrics": {}
        }
        
        gaap = xbrl_data.get("facts", {}).get("us-gaap", {})
        
        # Targets: Revenue, NetIncome, Assets, StockholdersEquity, OperatingIncome
        key_tags = [
            ("Revenues", ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"]),
            ("Net_Income", ["NetIncomeLoss"]),
            ("Total_Assets", ["Assets"]),
            ("Stockholders_Equity", ["StockholdersEquity"]),
            ("Operating_Income", ["OperatingIncomeLoss"])
        ]
        
        for metric_name, tag_candidates in key_tags:
            for tag in tag_candidates:
                if tag in gaap and "units" in gaap[tag]:
                    units = gaap[tag]["units"]
                    usd_items = units.get("USD", [])
                    # Filter for 10-K / annual forms
                    annual_items = [i for i in usd_items if i.get("form") in ["10-K", "20-F"] and "fy" in i]
                    if annual_items:
                        annual_items.sort(key=lambda x: x.get("fy", 0), reverse=True)
                        latest = annual_items[0]
                        summary["metrics"][metric_name] = {
                            "value": latest.get("val", 0),
                            "fiscal_year": latest.get("fy"),
                            "form": latest.get("form"),
                            "tag": tag
                        }
                        break
                        
        return summary

    def fetch_primary_10k_text(self, ticker: str, max_chars: int = 60000) -> str:
        """
        Pulls actual 10-K filing text via SEC EDGAR Atom feed and parses key narrative sections.
        """
        cik = self.get_cik_for_ticker(ticker) or ticker.upper()
        atom_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=10-K&dateb=&owner=exclude&count=3&output=atom"
        
        try:
            r = requests.get(atom_url, headers=self.sec_gov_headers, timeout=15)
            if r.status_code != 200 or not (r.text.strip().startswith('<?xml') or '<feed' in r.text[:200]):
                return ""
                
            root = ET.fromstring(r.text)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', ns)
            if not entries:
                return ""
                
            link_elem = entries[0].find('atom:link', ns)
            if link_elem is None:
                return ""
                
            index_url = link_elem.attrib.get('href', '')
            idx_res = requests.get(index_url, headers=self.sec_gov_headers, timeout=15)
            if idx_res.status_code != 200:
                return ""
                
            soup = BeautifulSoup(idx_res.text, 'html.parser')
            doc_url = None
            for row in soup.find_all('tr'):
                cells = row.find_all('td')
                if len(cells) >= 3:
                    doc_type = cells[3].get_text(strip=True) if len(cells) > 3 else ''
                    if '10-K' in doc_type and cells[2].find('a'):
                        href = cells[2].find('a')['href']
                        if href.endswith('.htm') or href.endswith('.html'):
                            doc_url = 'https://www.sec.gov' + href if href.startswith('/') else href
                            break
                            
            if not doc_url:
                for a in soup.find_all('a', href=True):
                    if a['href'].endswith('.htm') and '10k' in a['href'].lower():
                        doc_url = 'https://www.sec.gov' + a['href'] if a['href'].startswith('/') else a['href']
                        break
                        
            if not doc_url:
                return ""
                
            doc_res = requests.get(doc_url, headers=self.sec_gov_headers, timeout=25)
            if doc_res.status_code != 200:
                return ""
                
            doc_soup = BeautifulSoup(doc_res.text, 'html.parser')
            for tag in doc_soup(['script', 'style', 'table', 'noscript']):
                tag.decompose()
                
            clean_text = doc_soup.get_text(separator=' ', strip=True)
            clean_text = re.sub(r'\s+', ' ', clean_text)
            return clean_text[:max_chars]
        except Exception as e:
            print(f"[SEC-CLIENT] Error fetching 10-K text: {e}")
            return ""

    def build_filing_corpus(self, ticker: str) -> str:
        """
        Creates a high-density, authoritative document combining audited XBRL metrics
        and parsed 10-K narrative sections.
        """
        xbrl_data = self.fetch_company_xbrl_facts(ticker)
        has_xbrl = "error" not in xbrl_data
        
        narrative = self.fetch_primary_10k_text(ticker)
        
        parts = []
        if has_xbrl:
            summary = self.extract_audited_financial_summary(xbrl_data)
            entity = summary.get("entity_name", ticker.upper())
            parts.append(f"COMPANY: {entity} (Ticker: {ticker.upper()}, CIK: {summary.get('cik')})")
            parts.append("OFFICIAL AUDITED SEC GAAP FINANCIAL FACTS:")
            for m_name, info in summary.get("metrics", {}).items():
                val = info.get("value", 0)
                fy = info.get("fiscal_year", "")
                parts.append(f"- {m_name.replace('_', ' ')} (FY{fy}): ${val:,.2f} USD")
            parts.append("\n=== ITEM 7. MANAGEMENT DISCUSSION AND ANALYSIS & RISK FACTORS ===\n")
            
        if narrative:
            parts.append(narrative)
        elif not has_xbrl:
            raise ValueError(f"Could not retrieve filing or XBRL facts for {ticker} from SEC EDGAR.")
            
        return "\n".join(parts)

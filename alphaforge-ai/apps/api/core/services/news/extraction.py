from typing import Dict, List, Set, Tuple
from core.services.news.models import NormalizedArticle

class EntityExtractionEngine:
    """
    Scans article headlines and body text to identify companies, sectors, stocks,
    indices, and macroeconomic factors.
    """
    def __init__(self):
        # Company to ticker mapping
        self.company_keywords = {
            "Reliance": "RELIANCE",
            "RIL": "RELIANCE",
            "Tata Consultancy Services": "TCS",
            "TCS": "TCS",
            "Infosys": "INFY",
            "INFY": "INFY",
            "HDFC Bank": "HDFCBANK",
            "HDFC": "HDFCBANK",
            "Federal Reserve": "FED",
            "Fed": "FED",
            "Reserve Bank of India": "RBI",
            "RBI": "RBI"
        }

        # Index patterns
        self.index_keywords = {
            "Nifty": "NIFTY50",
            "Sensex": "SENSEX",
            "S&P 500": "SPX",
            "Nasdaq": "IXIC"
        }

        # Sector rules
        self.sector_keywords = {
            "RELIANCE": "ENERGY",
            "TCS": "TECHNOLOGY",
            "INFY": "TECHNOLOGY",
            "HDFCBANK": "FINANCIAL",
            "RBI": "FINANCIAL",
            "FED": "MACRO"
        }

    def extract_entities(self, headline: str, body: str) -> Tuple[List[str], List[str], List[str]]:
        """
        Returns (symbols, sectors, indices) detected in the texts.
        """
        text = f"{headline} {body}"
        symbols = set()
        sectors = set()
        indices = set()

        # Check companies
        for kw, sym in self.company_keywords.items():
            if re_search_word(kw, text):
                symbols.add(sym)
                if sym in self.sector_keywords:
                    sectors.add(self.sector_keywords[sym])

        # Check indices
        for kw, idx in self.index_keywords.items():
            if re_search_word(kw, text):
                indices.add(idx)

        # Basic fallback default category mapping
        if "energy" in text.lower() or "oil" in text.lower():
            sectors.add("ENERGY")
        if "technology" in text.lower() or "software" in text.lower() or "cloud" in text.lower():
            sectors.add("TECHNOLOGY")
        if "banking" in text.lower() or "finance" in text.lower() or "rates" in text.lower():
            sectors.add("FINANCIAL")

        return list(symbols), list(sectors), list(indices)

def re_search_word(word: str, text: str) -> bool:
    # Match matching word boundary
    pattern = r"\b" + re_escape_special(word) + r"\b"
    import re
    return bool(re.search(pattern, text, re.IGNORECASE))

def re_escape_special(pattern: str) -> str:
    import re
    return re.escape(pattern)

# Global extractor instance
entity_extraction_engine = EntityExtractionEngine()

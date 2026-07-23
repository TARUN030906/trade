import re
from typing import Dict, Any, Optional

class EntityResolver:
    """Matches text keywords to graph registry keys (SEC tickers, Executives alignment)."""
    
    MAPPING_RULES = {
        # Companies & Stocks
        r"\b(apple|aapl|iphone)\b": ("Apple Inc.", "Stock", "AAPL"),
        r"\b(microsoft|msft|windows)\b": ("Microsoft Corp.", "Stock", "MSFT"),
        r"\b(google|goog|alphabet|youtube)\b": ("Alphabet Inc.", "Stock", "GOOGL"),
        r"\b(nvidia|nvda|gpu)\b": ("NVIDIA Corp.", "Stock", "NVDA"),
        r"\b(tesla|tsla|musk|ev)\b": ("Tesla Inc.", "Stock", "TSLA"),
        
        # Executives
        r"\b(tim cook)\b": ("Tim Cook", "Executive", "EXEC-COOK"),
        r"\b(satya nadella)\b": ("Satya Nadella", "Executive", "EXEC-SATEY"),
        r"\b(jensen huang)\b": ("Jensen Huang", "Executive", "EXEC-HUANG"),
        
        # Indices
        r"\b(sp500|s&p 500|spy)\b": ("S&P 500 Index", "Index", "SPX"),
        r"\b(nasdaq|ndx|qqq)\b": ("NASDAQ 100", "Index", "NDX"),
        
        # Sectors
        r"\b(technology|tech|semiconductors)\b": ("Technology Sector", "Sector", "SEC-TECH"),
        r"\b(finance|banking|wall street)\b": ("Financial Services", "Sector", "SEC-FIN"),
        
        # Economic Indicators
        r"\b(inflation|cpi|interest rate|fed)\b": ("Fed Funds Rate", "Economic Indicator", "IND-FED")
    }

    @classmethod
    def resolve_entity(cls, text: str) -> Optional[Dict[str, str]]:
        clean_text = text.lower().strip()
        for pattern, (name, ent_type, ref) in cls.MAPPING_RULES.items():
            if re.search(pattern, clean_text):
                return {
                    "matched_name": name,
                    "entity_type": ent_type,
                    "external_ref_id": ref,
                    "resolution_score": "0.95",
                    "method": "REGEX_RULE_MATCH"
                }
                
        # Default fallback: title case representation
        words = [w for w in text.split() if w.isalnum()]
        if words:
            inferred_name = " ".join(words).title()
            return {
                "matched_name": inferred_name,
                "entity_type": "Unknown",
                "external_ref_id": f"GEN-{hash(inferred_name) % 10000}",
                "resolution_score": "0.40",
                "method": "HEURISTIC_FALLBACK"
            }
            
        return None

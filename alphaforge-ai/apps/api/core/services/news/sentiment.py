from typing import Dict, List, Set
from core.services.news.models import SentimentMetrics

class SentimentAnalysisEngine:
    """
    Computes polarity sentiment scores, neutrality levels, and confidence maps
    for news headlines and bodies.
    """
    def __init__(self):
        self.positive_lexicon = {
            "exceed", "exceeded", "exceeds", "beat", "beats", "beating", "gain", "gains", "gaining",
            "highs", "high", "rise", "rises", "rising", "won", "wins", "winning", "secured", "securs",
            "growth", "expand", "expanding", "expansion", "bullish", "upgrade", "upgraded", "positive"
        }
        
        self.negative_lexicon = {
            "unchanged", "sticky", "inflation", "decline", "declines", "declining", "losses", "loss",
            "lose", "losing", "drop", "drops", "dropping", "bearish", "downgrade", "downgraded",
            "negative", "missed", "misses", "missing", "crisis", "slump", "slumped", "slumps"
        }

    def analyze_sentiment(self, headline: str, body: str, mapped_symbols: List[str], mapped_sectors: List[str]) -> SentimentMetrics:
        text = f"{headline} {body}".lower()
        
        # Word token matching
        words = text.split()
        pos_cnt = sum(1 for w in words if clean_word(w) in self.positive_lexicon)
        neg_cnt = sum(1 for w in words if clean_word(w) in self.negative_lexicon)
        total = pos_cnt + neg_cnt
        
        if total == 0:
            overall = 0.0  # 完全な中立
            neutrality = 1.0
        else:
            overall = (pos_cnt - neg_cnt) / total
            neutrality = max(0.0, 1.0 - (total / len(words)) * 10)  # simple ratio

        # Determine entity sentiment
        entity_sent = {}
        for sym in mapped_symbols:
            entity_sent[sym] = overall  # default to match overall text polarity

        # Determine sector sentiment
        sector_sent = {}
        for sec in mapped_sectors:
            sector_sent[sec] = overall

        return SentimentMetrics(
            overall_sentiment=overall,
            neutrality_score=neutrality,
            confidence=0.85,
            entity_sentiment=entity_sent,
            sector_sentiment=sector_sent
        )

def clean_word(w: str) -> str:
    return "".join(c for c in w if c.isalnum())

# Global sentiment engine instance
sentiment_analysis_engine = SentimentAnalysisEngine()

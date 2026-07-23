import numpy as np
from typing import Dict, Any, List

class AlternativeDataManager:
    """
    Ingests and normalizes alternative intelligence sources including news sentiment, ESG metrics, weather index and macroeconomic indicators.
    """
    @staticmethod
    def aggregate_news_sentiment(sentiment_scores: List[float]) -> float:
        """
        Aggregates raw NLP news sentiment scores. Range: [-1.0 (very negative), 1.0 (very positive)].
        """
        if not sentiment_scores:
            return 0.0
        return float(np.mean(sentiment_scores))

    @staticmethod
    def calculate_esg_score_normalized(environmental: float, social: float, governance: float) -> Dict[str, Any]:
        """
        Combines E, S, and G profiles with equal weights into a unified ESG index (0 to 100).
        """
        total = float((environmental + social + governance) / 3.0)
        return {
            "environmental": environmental,
            "social": social,
            "governance": governance,
            "total_esg_score": round(total, 2)
        }

    @staticmethod
    def extract_macro_signals(
        gdp_growth: float,
        inflation_rate: float,
        interest_rate: float
    ) -> Dict[str, Any]:
        """
        Summarizes macroeconomic conditions: expansionary vs contractionary states.
        """
        # Simple macro regime scoring
        regime = "STABLE"
        if gdp_growth > 0.03 and inflation_rate < 0.04:
            regime = "EXPANSION"
        elif gdp_growth < 0.0 or inflation_rate > 0.06:
            regime = "STAGFLATION" if gdp_growth < 0.0 and inflation_rate > 0.05 else "CONTRACTION"
            
        return {
            "gdp_growth_pct": gdp_growth,
            "inflation_rate_pct": inflation_rate,
            "interest_rate_pct": interest_rate,
            "macro_regime": regime
        }

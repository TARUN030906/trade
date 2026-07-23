from typing import List
from core.services.news.models import ImpactMetrics

class ImpactEstimationEngine:
    """
    Rates importance scale, urgency levels, and identifies list of affected instruments.
    """
    def estimate_impact(self, headline: str, symbols: List[str], sectors: List[str]) -> ImpactMetrics:
        text = headline.lower()
        
        # 1. Importance mapping
        importance = "MEDIUM"
        if any(w in text for w in ["record high", "unchanged", "acquisition", "earnings", "repo rate"]):
            importance = "HIGH"
        if any(w in text for w in ["crisis", "crash", "black swan"]):
            importance = "CRITICAL"
        if len(symbols) == 0 and len(sectors) == 0:
            importance = "LOW"

        # 2. Urgency mapping
        urgency = "MEDIUM"
        if any(w in text for w in ["breaking", "now", "secures", "announces", "secures"]):
            urgency = "HIGH"
            
        return ImpactMetrics(
            affected_symbols=symbols,
            affected_sectors=sectors,
            importance=importance,
            urgency_level=urgency,
            time_sensitivity="HIGH" if urgency == "HIGH" else "MEDIUM"
        )

# Global impact estimator
impact_estimation_engine = ImpactEstimationEngine()

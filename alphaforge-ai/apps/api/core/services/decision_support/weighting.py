from typing import List, Dict, Any
from core.services.decision_support.models import EvidenceObject, SignalDirection

class EvidenceWeightingEngine:
    """
    Applies modular reputation weights and timeframe multipliers to normalize
    and prioritize different sources of evidence.
    """
    def __init__(self):
        # Default reputation weights for various modules
        self.module_weights = {
            "RISK_ENGINE": 0.95,
            "OPTIONS_ANALYTICS": 0.85,
            "GREEKS_ANALYTICS": 0.80,
            "TECHNICAL_ANALYSIS": 0.75,
            "PATTERN_RECOGNITION": 0.70,
            "VOLUME_ANALYSIS": 0.70,
            "NEWS_INTELLIGENCE": 0.55,
            "MARKET_REGIME": 0.75,
        }

        # Multipliers based on timeframe length
        self.timeframe_multipliers = {
            "1m": 0.60,
            "5m": 0.75,
            "15m": 0.85,
            "1h": 0.95,
            "4h": 1.00,
            "1d": 1.10
        }

    def get_effective_weight(self, ev: EvidenceObject) -> float:
        """
        Calculates the final weight of an evidence object based on source module reputation,
        timeframe strength, and internal signal strength.
        """
        base_w = self.module_weights.get(ev.source_module, 0.60)
        tf_mult = self.timeframe_multipliers.get(ev.timeframe, 0.80)
        
        # Effective weight: combination of base reputation, timeframe strength, and internal confidence
        return base_w * tf_mult * ev.confidence

    def compute_weighted_impact(self, evidence_list: List[EvidenceObject]) -> Dict[SignalDirection, float]:
        """
        Groups evidence by signal direction and returns the total weighted strength for each direction.
        """
        impacts = {
            SignalDirection.BULLISH: 0.0,
            SignalDirection.BEARISH: 0.0,
            SignalDirection.NEUTRAL: 0.0
        }
        
        for ev in evidence_list:
            w = self.get_effective_weight(ev)
            impacts[ev.signal_direction] += ev.strength * w
            
        return impacts

# Global instances
weighting_engine = EvidenceWeightingEngine()

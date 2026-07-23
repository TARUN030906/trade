from typing import Dict, List, Tuple
from core.services.regime.models import MarketRegimeType

class EvidenceFusionEngine:
    """
    Fuses technical features, patterns, and news sentiment to form cohesive confidence metrics
    and agreement/disagreement summaries for the regime classifier.
    """
    def compute_confidence(self, features: Dict[str, float], regime: MarketRegimeType) -> Tuple[float, List[str], List[str]]:
        """
        Combines feature metrics to output:
          - Overall confidence score (0.0 to 1.0)
          - Supporting evidence reasons
          - Conflicting evidence reasons
        """
        td = features.get("trend_direction", 0.0)
        ts = features.get("trend_strength", 0.0)
        mom = features.get("momentum", 0.0)
        vol = features.get("volatility", 0.0)
        vr = features.get("volume_ratio", 1.0)
        sent = features.get("news_sentiment", 0.0)
        pdens = features.get("pattern_density", 0.0)
        prox = features.get("support_resistance_proximity", 0.5)

        supporting = []
        conflicting = []
        
        # Base confidence calculated from information completeness
        completeness = 1.0 if len(features) >= 8 else (len(features) / 8.0)
        
        # We compute agreement/conflict alignment score based on current regime
        alignment = 0.5
        
        if regime in (MarketRegimeType.STRONG_UPTREND, MarketRegimeType.WEAK_UPTREND):
            # Bullish indicators: td > 0, mom > 0, sent > 0
            bullish_count = 0
            if td > 0: bullish_count += 1
            if mom > 0: bullish_count += 1
            if sent > 0: bullish_count += 1
            
            alignment = (bullish_count / 3.0) * 0.8 + 0.2
            
            if td <= 0: conflicting.append("EMA trend direction is non-bullish")
            if mom <= 0: conflicting.append("RSI Momentum indicates bearish bias")
            if sent < 0: conflicting.append("News sentiment is negative")
            
            if td > 0: supporting.append("EMA trend direction is bullish")
            if mom > 0: supporting.append("RSI Momentum is positive")
            if sent > 0: supporting.append("News sentiment supports growth")
            
        elif regime in (MarketRegimeType.STRONG_DOWNTREND, MarketRegimeType.WEAK_DOWNTREND):
            # Bearish indicators: td < 0, mom < 0, sent < 0
            bearish_count = 0
            if td < 0: bearish_count += 1
            if mom < 0: bearish_count += 1
            if sent < 0: bearish_count += 1
            
            alignment = (bearish_count / 3.0) * 0.8 + 0.2
            
            if td >= 0: conflicting.append("EMA trend direction is non-bearish")
            if mom >= 0: conflicting.append("RSI Momentum suggests bullishness")
            if sent > 0: conflicting.append("News sentiment is positive")
            
            if td < 0: supporting.append("EMA trend direction is bearish")
            if mom < 0: supporting.append("RSI Momentum is negative")
            if sent < 0: supporting.append("News sentiment is negative")
            
        elif regime == MarketRegimeType.HIGH_VOLATILITY:
            if vol > 0.6:
                supporting.append("High volatility coefficient validated by ATR indicators")
                alignment = 0.9
            else:
                conflicting.append("ATR volatility ratio is relatively low")
                alignment = 0.4
                
        elif regime == MarketRegimeType.LOW_VOLATILITY:
            if vol < 0.25:
                supporting.append("Volatility indicators show severe price compression")
                alignment = 0.9
            else:
                conflicting.append("Volatility metrics are elevated")
                alignment = 0.4
                
        elif regime == MarketRegimeType.RANGE_BOUND:
            if 0.35 < prox < 0.65:
                supporting.append("Mid-range price stagnation supported by SNR statistics")
                alignment = 0.8
            else:
                conflicting.append("Price is testing range extremes")
                alignment = 0.5
                
        else:
            # Neutral / default alignment
            alignment = 0.6
            supporting.append("Indicators show symmetrical alignment")

        # Compute combined confidence score
        confidence = float(alignment * 0.8 + completeness * 0.2)
        confidence = max(0.0, min(1.0, confidence))
        
        return confidence, supporting, conflicting

evidence_fusion_engine = EvidenceFusionEngine()

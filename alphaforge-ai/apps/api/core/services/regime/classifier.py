from typing import Dict, Tuple, List
from core.services.regime.models import MarketRegimeType

class RegimeClassifier:
    """
    Classifies market conditions into distinct regimes using extracted features.
    """
    def classify(self, features: Dict[str, float]) -> Tuple[MarketRegimeType, List[str], List[str]]:
        """
        Runs logic rules to classify features list.
        Returns:
            Tuple of (MarketRegimeType, list of supporting reasons, list of conflicting reasons)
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

        # 1. High Volatility Check
        if vol > 0.75:
            supporting.append(f"ATR volatility ratio is extremely high ({vol:.2f})")
            if vr > 1.5:
                supporting.append(f"Volume expansion confirms high volatility ({vr:.2f})")
            else:
                conflicting.append(f"Volume ratio is low/neutral ({vr:.2f}) despite high volatility")
            return MarketRegimeType.HIGH_VOLATILITY, supporting, conflicting

        # 2. Breakouts / Breakdowns
        if pdens > 0.6 and vr > 1.4:
            if td > 0.2:
                supporting.append(f"Ascending break trigger with volume ratio {vr:.2f}")
                if mom < -0.1:
                    conflicting.append("Momentum is slightly negative during the breakout")
                return MarketRegimeType.BREAKOUT_PHASE, supporting, conflicting
            elif td < -0.2:
                supporting.append(f"Descending breakdown signal on heavy volume ({vr:.2f})")
                if mom > 0.1:
                    conflicting.append("Momentum is slightly positive during the breakdown")
                return MarketRegimeType.BREAKDOWN_PHASE, supporting, conflicting

        # 3. Trends
        if td >= 0.7:
            supporting.append(f"All standard EMAs aligned bullish (trend direction: {td:.2f})")
            if ts > 0.35:
                supporting.append(f"Trend strength indicator ADX confirms trend ({ts:.2f})")
                if mom < 0.0:
                    conflicting.append(f"Momentum RSI is weak/negative ({mom:.2f}) despite strong uptrend")
                return MarketRegimeType.STRONG_UPTREND, supporting, conflicting
            else:
                conflicting.append(f"ADX strength indicates a fragile/weak trend ({ts:.2f})")
                return MarketRegimeType.WEAK_UPTREND, supporting, conflicting

        if td <= -0.7:
            supporting.append(f"EMA averages indicate negative alignment (trend direction: {td:.2f})")
            if ts > 0.35:
                supporting.append(f"ADX strength confirms a heavy trend ({ts:.2f})")
                if mom > 0.0:
                    conflicting.append(f"Momentum RSI is bullish ({mom:.2f}) during index contraction")
                return MarketRegimeType.STRONG_DOWNTREND, supporting, conflicting
            else:
                conflicting.append(f"ADX trend strength is low ({ts:.2f}) during market downgrade")
                return MarketRegimeType.WEAK_DOWNTREND, supporting, conflicting

        # 4. Accumulation & Distribution
        if abs(td) < 0.3:
            if vr > 1.25:
                if prox < 0.25:
                    supporting.append(f"Volume expansion near range support ({prox:.2f})")
                    if sent < -0.3:
                        conflicting.append("Negative news sentiment conflicts with accumulation")
                    return MarketRegimeType.ACCUMULATION, supporting, conflicting
                elif prox > 0.75:
                    supporting.append(f"Volume expansion near range resistance ({prox:.2f})")
                    if sent > 0.3:
                        conflicting.append("Bullish news sentiment conflicts with typical distribution patterns")
                    return MarketRegimeType.DISTRIBUTION, supporting, conflicting

        # 5. Recovery & Correction
        if 0.0 < td < 0.7 and sent > 0.2:
            supporting.append(f"Positive sentiment ({sent:.2f}) coinciding with mild bullish shift")
            if mom < -0.1:
                conflicting.append("Momentum remains slightly bearish")
            return MarketRegimeType.RECOVERY, supporting, conflicting

        if -0.7 < td < 0.0 and sent < -0.2:
            supporting.append(f"Negative news sentiment ({sent:.2f}) confirming correction")
            if mom > 0.1:
                conflicting.append("Momentum shows brief counter-trend strength")
            return MarketRegimeType.CORRECTION, supporting, conflicting

        # 6. Range/Sideways
        if abs(td) < 0.3:
            supporting.append(f"Sideways EMA crossovers (trend direction: {td:.2f})")
            if vol < 0.2:
                supporting.append("Volatility is compressed")
                return MarketRegimeType.LOW_VOLATILITY, supporting, []
            
            if 0.35 < prox < 0.65:
                supporting.append("Price consolidates inside center of recent ranges")
                return MarketRegimeType.RANGE_BOUND, supporting, []
            
            return MarketRegimeType.SIDEWAYS, supporting, []

        return MarketRegimeType.NEUTRAL, ["Standard neutral characteristics"], []

regime_classifier = RegimeClassifier()

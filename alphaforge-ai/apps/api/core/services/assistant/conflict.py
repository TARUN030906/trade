import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

class ConflictAnalyzer:
    """
    Conflict Analyzer for AlphaForge AI Research Assistant.
    Compares evidence indicators (e.g., technicals vs news sentiment) to compute
    confidence levels, supporting factors, and conflicting factors.
    """

    @classmethod
    def analyze_conflicts(
        cls, 
        supporting_evidence: Dict[str, Any], 
        conflicting_evidence: Dict[str, Any]
    ) -> Tuple[float, List[str], List[str]]:
        """
        Runs rules to inspect contradictions in gathered metrics.
        Returns: (confidence, supporting_factors, conflicting_factors)
        """
        supporting_factors = []
        conflicting_factors = []
        base_confidence = 1.0

        # Examine Market Regime
        regime = supporting_evidence.get("market_regime", {})
        regime_dir = regime.get("current_regime", "")
        regime_confidence = regime.get("confidence", 1.0)
        
        if regime_dir:
            supporting_factors.append(f"Market Regime is evaluated as {regime_dir} (Confidence: {regime_confidence:.0%})")
            base_confidence *= (0.5 + 0.5 * regime_confidence)

        # Examine Technical Indicators (RSI / MACD)
        ta = supporting_evidence.get("technical_analysis", {})
        rsi = ta.get("rsi_14", 50.0)
        macd = ta.get("macd", {})
        
        # Bullish/Bearish indications
        is_ta_bullish = False
        is_ta_bearish = False
        
        if rsi > 60:
            supporting_factors.append(f"RSI indicator shows strong positive momentum (RSI: {rsi:.1f})")
            is_ta_bullish = True
        elif rsi < 40:
            supporting_factors.append(f"RSI indicator shows oversold/downward momentum (RSI: {rsi:.1f})")
            is_ta_bearish = True
            
        macd_hist = macd.get("histogram", 0.0)
        if macd_hist > 0:
            supporting_factors.append("MACD histogram is positive (bullish momentum indicator)")
            if not is_ta_bearish: is_ta_bullish = True
        elif macd_hist < 0:
            supporting_factors.append("MACD histogram is negative (bearish momentum indicator)")
            if not is_ta_bullish: is_ta_bearish = True

        # Examine News Sentiment
        news = supporting_evidence.get("news", {})
        avg_sent = news.get("average_sentiment", 0.0)
        if avg_sent > 0.2:
            supporting_factors.append(f"Aggregate news sentiment is positive (+{avg_sent:.2f})")
            # If TA is bearish but news is bullish -> conflict!
            if is_ta_bearish:
                conflicting_factors.append("News sentiment is bullish but Technical Indicators are bearish.")
                base_confidence -= 0.15
        elif avg_sent < -0.2:
            supporting_factors.append(f"Aggregate news sentiment is negative ({avg_sent:.2f})")
            # If TA is bullish but news is bearish -> conflict!
            if is_ta_bullish:
                conflicting_factors.append("News sentiment is bearish but Technical Indicators are bullish.")
                base_confidence -= 0.15

        # Check explicit conflicts gathered by evidence collector
        explicit_conflicts = conflicting_evidence.copy()
        for idx, (source, content) in enumerate(explicit_conflicts.items()):
            if isinstance(content, dict):
                for k, v in content.items():
                    conflicting_factors.append(f"[{source.upper()}] {k}: {v}")
            else:
                conflicting_factors.append(f"[{source.upper()}] {content}")
            base_confidence -= 0.05

        # Confined boundaries
        confidence = max(0.2, min(1.0, base_confidence))

        return confidence, supporting_factors, conflicting_factors

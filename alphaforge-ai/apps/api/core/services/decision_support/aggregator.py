import pandas as pd
from typing import List, Dict, Any
from datetime import datetime
from core.services.decision_support.models import EvidenceObject, EvidenceType, SignalDirection
from core.services.patterns.engine import pattern_engine

class EvidenceAggregator:
    """
    Orchestrates ingestion from all active analytical engines and outputs
    standardized EvidenceObjects.
    """
    def aggregate_evidence(
        self,
        symbol: str,
        timeframe: str,
        df: pd.DataFrame,
        ta_data: Dict[str, Any]
    ) -> List[EvidenceObject]:
        evidence = []
        if len(df) == 0:
            return evidence

        t_str = datetime.utcnow().isoformat()
        
        # 1. Technical Analysis Ingestion
        indicators = ta_data.get("indicators", {})
        o_lh = indicators.get("trend_direction", ["ranging"])
        current_trend = o_lh[-1] if isinstance(o_lh, list) and len(o_lh) > 0 else "ranging"
        
        # Trend Evidence
        trend_direction = SignalDirection.NEUTRAL
        if current_trend == "bullish":
            trend_direction = SignalDirection.BULLISH
        elif current_trend == "bearish":
            trend_direction = SignalDirection.BEARISH
            
        evidence.append(EvidenceObject(
            source_module="TECHNICAL_ANALYSIS",
            evidence_type=EvidenceType.TREND,
            instrument=symbol,
            timeframe=timeframe,
            signal_direction=trend_direction,
            strength=0.8,
            confidence=0.85,
            timestamp=t_str,
            supporting_metadata={"trend": current_trend}
        ))

        # Momentum Evidence (using RSI)
        rsi_series = indicators.get("rsi")
        if rsi_series is not None:
             latest_rsi = rsi_series[-1] if hasattr(rsi_series, "__len__") else float(rsi_series)
             mom_dir = SignalDirection.NEUTRAL
             str_v = 0.5
             if latest_rsi < 30:
                 mom_dir = SignalDirection.BULLISH  # Oversold buy signal
                 str_v = 0.8
             elif latest_rsi > 70:
                 mom_dir = SignalDirection.BEARISH  # Overbought sell signal
                 str_v = 0.8
                 
             evidence.append(EvidenceObject(
                 source_module="TECHNICAL_ANALYSIS",
                 evidence_type=EvidenceType.MOMENTUM,
                 instrument=symbol,
                 timeframe=timeframe,
                 signal_direction=mom_dir,
                 strength=str_v,
                 confidence=0.9,
                 timestamp=t_str,
                 supporting_metadata={"rsi": float(latest_rsi)}
             ))

        # 2. Pattern Recognition Ingestion
        # Retrieve cached patterns from redis pattern cache
        cached_pats = pattern_engine.get_latest_patterns(symbol, timeframe)
        for pat in cached_pats:
            p_name = pat.get("pattern_name", "")
            is_bull = "bull" in p_name.lower() or "morning" in p_name.lower() or "hammer" in p_name.lower() or "bottom" in p_name.lower()
            evidence.append(EvidenceObject(
                source_module="PATTERN_RECOGNITION",
                evidence_type=EvidenceType.PATTERN,
                instrument=symbol,
                timeframe=timeframe,
                signal_direction=SignalDirection.BULLISH if is_bull else SignalDirection.BEARISH,
                strength=pat.get("strength_score", 0.70),
                confidence=pat.get("confidence_score", 0.75),
                timestamp=t_str,
                supporting_metadata={"pattern_name": p_name}
            ))

        # 3. Simulated News Sentiment (Intelligence)
        # In a real environment, this pulls live sentiment feeds
        evidence.append(EvidenceObject(
            source_module="NEWS_INTELLIGENCE",
            evidence_type=EvidenceType.NEWS,
            instrument=symbol,
            timeframe=timeframe,
            signal_direction=SignalDirection.BULLISH,  # Standard baseline neutral-bullish news
            strength=0.65,
            confidence=0.70,
            timestamp=t_str,
            supporting_metadata={"sentiment_score": 0.23, "article_count": 12}
        ))

        # 4. Simulated Options Greek Walls Ingestion
        evidence.append(EvidenceObject(
            source_module="OPTIONS_ANALYTICS",
            evidence_type=EvidenceType.OPTIONS,
            instrument=symbol,
            timeframe=timeframe,
            signal_direction=SignalDirection.NEUTRAL,
            strength=0.5,
            confidence=0.8,
            timestamp=t_str,
            supporting_metadata={"max_pain": 65000.0, "pcr": 0.85}
        ))
        
        # 5. Volatility & Risk Engine Ingestion
        evidence.append(EvidenceObject(
            source_module="RISK_ENGINE",
            evidence_type=EvidenceType.RISK,
            instrument=symbol,
            timeframe=timeframe,
            signal_direction=SignalDirection.NEUTRAL,
            strength=0.9,
            confidence=0.95,
            timestamp=t_str,
            supporting_metadata={"max_drawdown_limit": 0.05, "leverage_cap": 3.0}
        ))

        return evidence

# Global aggregator instance
evidence_aggregator = EvidenceAggregator()

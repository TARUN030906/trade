from typing import List, Dict, Any
import numpy as np
import pandas as pd
from core.services.patterns.base import PatternPlugin, PatternType, DetectedPattern
from core.services.patterns.validation import PatternValidationEngine
from core.services.patterns.confidence import PatternConfidenceEngine
from core.services.ta.indicators import to_series, calculate_sma

class BreakoutPatternsPlugin(PatternPlugin):
    """
    Plugin identifying support/resistance breakouts, volume surges, and false breakouts.
    """
    def __init__(self):
        super().__init__(name="Breakouts", pattern_type=PatternType.BREAKOUT)

    def detect(self, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        patterns = []
        if len(df) < 20 or ta is None:
            return patterns

        c = df["close"].values
        o = df["open"].values
        h = df["high"].values
        l = df["low"].values
        v = df["volume"].values
        t = df["timestamp"].values

        # Retrieve static levels from TA snapshot indicators if available
        # We can look at option walls or default S/R values
        indicators = ta.get("indicators", {})
        supply_demand = ta.get("supply_demand", {})
        
        static_pivots = supply_demand.get("pivots", {})
        r1 = static_pivots.get("r1")
        s1 = static_pivots.get("s1")

        vol_sma = calculate_sma(df["volume"], 20).values
        
        # We scan the latest candle index
        i = len(df) - 1
        
        # 1. Volume Breakout
        if i >= 1 and not pd.isna(vol_sma[i]) and vol_sma[i] > 0:
            if v[i] > 2.0 * vol_sma[i]:
                pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:VolumeBreakout:{i}"
                patterns.append(DetectedPattern(
                    id=pat_id,
                    symbol=df["symbol"].iloc[0],
                    timeframe=df["timeframe"].iloc[0],
                    pattern_name="Volume Breakout",
                    pattern_type=self.pattern_type,
                    start_index=i-1,
                    end_index=i,
                    start_time=str(t[i-1]),
                    end_time=str(t[i]),
                    points=[{"index": i, "price": float(c[i])}],
                    confidence_score=0.8,
                    strength_score=0.9,
                    quality_score=0.8,
                    completion_pct=100.0,
                    meta={"volume_ratio": float(v[i] / vol_sma[i])}
                ))

        # 2. Support / Resistance Breakout
        if r1 is not None and c[i] > r1 and c[i-1] <= r1:
            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:ResistanceBreakout:{i}"
            patterns.append(DetectedPattern(
                id=pat_id,
                symbol=df["symbol"].iloc[0],
                timeframe=df["timeframe"].iloc[0],
                pattern_name="Resistance Breakout",
                pattern_type=self.pattern_type,
                start_index=i-1,
                end_index=i,
                start_time=str(t[i-1]),
                end_time=str(t[i]),
                points=[{"index": i, "price": float(c[i])}],
                confidence_score=0.85,
                strength_score=0.8,
                quality_score=0.85,
                completion_pct=100.0,
                meta={"resistance_level": float(r1)}
            ))
            
        elif s1 is not None and c[i] < s1 and c[i-1] >= s1:
            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:SupportBreakout:{i}"
            patterns.append(DetectedPattern(
                id=pat_id,
                symbol=df["symbol"].iloc[0],
                timeframe=df["timeframe"].iloc[0],
                pattern_name="Support Breakout",
                pattern_type=self.pattern_type,
                start_index=i-1,
                end_index=i,
                start_time=str(t[i-1]),
                end_time=str(t[i]),
                points=[{"index": i, "price": float(c[i])}],
                confidence_score=0.85,
                strength_score=0.8,
                quality_score=0.85,
                completion_pct=100.0,
                meta={"support_level": float(s1)}
            ))

        # 3. False Breakout
        # Price pierces above R1 but drops back to close below it
        if r1 is not None and h[i] > r1 and c[i] < r1 and o[i] < r1:
            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:FalseBearishBreakout:{i}"
            patterns.append(DetectedPattern(
                id=pat_id,
                symbol=df["symbol"].iloc[0],
                timeframe=df["timeframe"].iloc[0],
                pattern_name="False Breakout (Resistance)",
                pattern_type=self.pattern_type,
                start_index=i,
                end_index=i,
                start_time=str(t[i]),
                end_time=str(t[i]),
                points=[{"index": i, "price": float(h[i])}],
                confidence_score=0.7,
                strength_score=0.6,
                quality_score=0.75,
                completion_pct=100.0,
                risk_notes=["Bull trap signal detected"]
            ))
            
        elif s1 is not None and l[i] < s1 and c[i] > s1 and o[i] > s1:
            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:FalseBullishBreakout:{i}"
            patterns.append(DetectedPattern(
                id=pat_id,
                symbol=df["symbol"].iloc[0],
                timeframe=df["timeframe"].iloc[0],
                pattern_name="False Breakout (Support)",
                pattern_type=self.pattern_type,
                start_index=i,
                end_index=i,
                start_time=str(t[i]),
                end_time=str(t[i]),
                points=[{"index": i, "price": float(l[i])}],
                confidence_score=0.7,
                strength_score=0.6,
                quality_score=0.75,
                completion_pct=100.0,
                risk_notes=["Bear trap signal detected"]
            ))

        return patterns

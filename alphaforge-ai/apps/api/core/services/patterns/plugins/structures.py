from typing import List, Dict, Any
import numpy as np
import pandas as pd
from core.services.patterns.base import PatternPlugin, PatternType, DetectedPattern
from core.services.ta.market_structure import detect_market_structure

class MarketStructuresPlugin(PatternPlugin):
    """
    Plugin extracting structural elements (BOS, ChoCh, Swing Peaks) from market data.
    """
    def __init__(self):
        super().__init__(name="MarketStructures", pattern_type=PatternType.STRUCTURE)

    def detect(self, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        patterns = []
        if len(df) < 10:
            return patterns

        h = df["high"]
        l = df["low"]
        c = df["close"]
        t = df["timestamp"].values

        # Call market structure detector
        struct = detect_market_structure(h, l, c)
        
        # 1. Swings High / Low
        sh = struct["swing_highs"]
        sl = struct["swing_lows"]
        labels = struct["labels"]
        
        latest_idx = len(df) - 1
        
        # Scan through recent indexes
        for i in range(len(df) - 5, len(df)):
            if i < 0:
                continue
                
            label = labels.iloc[i]
            if label in ["HH", "HL", "LH", "LL"]:
                pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:StructureLabel:{label}:{i}"
                patterns.append(DetectedPattern(
                    id=pat_id,
                    symbol=df["symbol"].iloc[0],
                    timeframe=df["timeframe"].iloc[0],
                    pattern_name=f"Market Structure Peak ({label})",
                    pattern_type=self.pattern_type,
                    start_index=i,
                    end_index=i,
                    start_time=str(t[i]),
                    end_time=str(t[i]),
                    points=[{"index": i, "price": float(h.iloc[i] if "H" in label else l.iloc[i])}],
                    confidence_score=0.8,
                    strength_score=0.7,
                    quality_score=0.8,
                    completion_pct=100.0,
                    meta={"label": label}
                ))

        # 2. Break of Structure (BOS) & Change of Character (ChoCh)
        # If trend direction changed recently, we add a transition pattern
        trend_direction = struct["trend_direction"]
        if len(trend_direction) >= 2:
            current_trend = trend_direction.iloc[-1]
            prev_trend = trend_direction.iloc[-2]
            
            if current_trend != prev_trend:
                pat_name = "Change of Character (ChoCh)" if prev_trend == "ranging" else "Break of Structure (BOS)"
                pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:TrendTransition:{current_trend}:{latest_idx}"
                
                patterns.append(DetectedPattern(
                    id=pat_id,
                    symbol=df["symbol"].iloc[0],
                    timeframe=df["timeframe"].iloc[0],
                    pattern_name=pat_name,
                    pattern_type=self.pattern_type,
                    start_index=latest_idx - 1,
                    end_index=latest_idx,
                    start_time=str(t[latest_idx - 1]),
                    end_time=str(t[latest_idx]),
                    points=[{"index": latest_idx, "price": float(c.iloc[latest_idx])}],
                    confidence_score=0.9,
                    strength_score=0.85,
                    quality_score=0.9,
                    completion_pct=100.0,
                    meta={"from_trend": prev_trend, "to_trend": current_trend}
                ))

        return patterns

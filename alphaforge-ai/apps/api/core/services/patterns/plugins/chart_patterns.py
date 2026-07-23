from typing import List, Dict, Any
import numpy as np
import pandas as pd
from core.services.patterns.base import PatternPlugin, PatternType, DetectedPattern, PatternScore
from core.services.patterns.validation import PatternValidationEngine
from core.services.patterns.confidence import PatternConfidenceEngine
from core.services.ta.market_structure import detect_swings

class ChartPatternsPlugin(PatternPlugin):
    """
    Registry plugin scanning classic chart patterns (Tops/Bottoms, H&S, Triangles, wedges).
    """
    def __init__(self):
        super().__init__(name="ChartPatterns", pattern_type=PatternType.CHART)

    def detect(self, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        patterns = []
        if len(df) < 5:
            return patterns

        h = df["high"]
        l = df["low"]
        c = df["close"]
        t = df["timestamp"].values

        # 1. Fetch swing point indices
        window = max(1, min(4, len(df) // 6))
        sw = detect_swings(h, l, window=window)
        sh_series = sw["swing_highs"]
        sl_series = sw["swing_lows"]
        
        # Extracted swing peaks and valleys details: index and value
        high_swings = [{"idx": i, "price": float(sh_series.iloc[i])} for i in range(len(sh_series)) if not pd.isna(sh_series.iloc[i])]
        low_swings = [{"idx": i, "price": float(sl_series.iloc[i])} for i in range(len(sl_series)) if not pd.isna(sl_series.iloc[i])]

        # --- Double Top / Double Bottom ---
        if len(high_swings) >= 2:
            for j in range(1, len(high_swings)):
                p1, p2 = high_swings[j-1], high_swings[j]
                pct_diff = abs(p1["price"] - p2["price"]) / max(p1["price"], 1e-9)
                if pct_diff < 0.015:  # within 1.5% limit
                    # Look for lowest trough close between peaks
                    chunk_c = c.iloc[p1["idx"]:p2["idx"]+1]
                    if len(chunk_c) >= 3:
                        trough = chunk_c.min()
                        # If price currently breaks down below trough, confirm double top!
                        latest_close = c.iloc[-1]
                        if latest_close < trough:
                            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:DoubleTop:{p2['idx']}"
                            patterns.append(DetectedPattern(
                                id=pat_id,
                                symbol=df["symbol"].iloc[0],
                                timeframe=df["timeframe"].iloc[0],
                                pattern_name="Double Top",
                                pattern_type=self.pattern_type,
                                start_index=p1["idx"],
                                end_index=len(df)-1,
                                start_time=str(t[p1["idx"]]),
                                end_time=str(t[-1]),
                                points=[p1, {"idx": int((p1["idx"]+p2["idx"])/2), "price": float(trough)}, p2],
                                confidence_score=0.8,
                                strength_score=0.7,
                                quality_score=0.75,
                                completion_pct=100.0
                            ))
                            
        if len(low_swings) >= 2:
            for j in range(1, len(low_swings)):
                p1, p2 = low_swings[j-1], low_swings[j]
                pct_diff = abs(p1["price"] - p2["price"]) / max(p1["price"], 1e-9)
                if pct_diff < 0.015:
                    chunk_c = c.iloc[p1["idx"]:p2["idx"]+1]
                    if len(chunk_c) >= 3:
                        peak = chunk_c.max()
                        latest_close = c.iloc[-1]
                        if latest_close > peak:
                            pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:DoubleBottom:{p2['idx']}"
                            patterns.append(DetectedPattern(
                                id=pat_id,
                                symbol=df["symbol"].iloc[0],
                                timeframe=df["timeframe"].iloc[0],
                                pattern_name="Double Bottom",
                                pattern_type=self.pattern_type,
                                start_index=p1["idx"],
                                end_index=len(df)-1,
                                start_time=str(t[p1["idx"]]),
                                end_time=str(t[-1]),
                                points=[p1, {"idx": int((p1["idx"]+p2["idx"])/2), "price": float(peak)}, p2],
                                confidence_score=0.8,
                                strength_score=0.7,
                                quality_score=0.75,
                                completion_pct=100.0
                            ))

        # --- Head & Shoulders ---
        if len(high_swings) >= 3:
            for j in range(2, len(high_swings)):
                p1, p2, p3 = high_swings[j-2], high_swings[j-1], high_swings[j]
                # Head must be higher than left & right shoulders
                if p2["price"] > p1["price"] and p2["price"] > p3["price"]:
                    # Left and right shoulders must be within 3% of each other
                    sh_diff = abs(p1["price"] - p3["price"]) / max(p1["price"], 1e-9)
                    if sh_diff < 0.03:
                        pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:HeadAndShoulders:{p3['idx']}"
                        patterns.append(DetectedPattern(
                            id=pat_id,
                            symbol=df["symbol"].iloc[0],
                            timeframe=df["timeframe"].iloc[0],
                            pattern_name="Head & Shoulders",
                            pattern_type=self.pattern_type,
                            start_index=p1["idx"],
                            end_index=p3["idx"],
                            start_time=str(t[p1["idx"]]),
                            end_time=str(t[p3["idx"]]),
                            points=[p1, p2, p3],
                            confidence_score=0.85,
                            strength_score=0.8,
                            quality_score=0.85,
                            completion_pct=90.0,
                            risk_notes=["Watch necklines breakout support levels"]
                        ))

        # --- Symmetrical Triangle ---
        if len(high_swings) >= 2 and len(low_swings) >= 2:
            h1, h2 = high_swings[-2], high_swings[-1]
            l1, l2 = low_swings[-2], low_swings[-1]
            
            # Triangle requires lower high and higher low
            if h2["price"] < h1["price"] and l2["price"] > l1["price"]:
                # Ensure they overlap chronologically
                t_start = min(h1["idx"], l1["idx"])
                pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:SymmetricalTriangle:{h2['idx']}"
                patterns.append(DetectedPattern(
                    id=pat_id,
                    symbol=df["symbol"].iloc[0],
                    timeframe=df["timeframe"].iloc[0],
                    pattern_name="Symmetrical Triangle",
                    pattern_type=self.pattern_type,
                    start_index=t_start,
                    end_index=max(h2["idx"], l2["idx"]),
                    start_time=str(t[t_start]),
                    end_time=str(t[-1]),
                    points=[h1, l1, h2, l2],
                    confidence_score=0.75,
                    strength_score=0.65,
                    quality_score=0.7,
                    completion_pct=75.0,
                    risk_notes=["Breakout direction is currently neutral"]
                ))

        return patterns

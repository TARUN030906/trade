from typing import List, Dict, Any
import numpy as np
import pandas as pd
from core.services.patterns.base import PatternPlugin, PatternType, DetectedPattern, PatternScore
from core.services.patterns.validation import PatternValidationEngine
from core.services.patterns.confidence import PatternConfidenceEngine

class CandlestickPatternsPlugin(PatternPlugin):
    """
    Plugin scanning candlestick formations vectorized or via iteration fallback.
    """
    def __init__(self):
        super().__init__(name="Candlesticks", pattern_type=PatternType.CANDLESTICK)

    def detect(self, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        patterns = []
        if len(df) < 5:
            return patterns

        o = df["open"].values
        h = df["high"].values
        l = df["low"].values
        c = df["close"].values
        t = df["timestamp"].values

        body = np.abs(c - o)
        candle_range = h - l
        # Avoid zero division
        candle_range = np.where(candle_range == 0, 1e-9, candle_range)
        
        upper_shadow = h - np.maximum(o, c)
        lower_shadow = np.minimum(o, c) - l
        
        # Boolean masks for basic metrics
        is_doji = body / candle_range < 0.1
        is_marubozu = body / candle_range > 0.9
        is_bullish = c > o
        is_bearish = c < o
        
        # Scan through prices
        for i in range(2, len(df)):
            pattern_name = None
            start_idx = i
            
            # --- 1-candle patterns ---
            # Doji
            if is_doji[i]:
                pattern_name = "Doji"
            # Hammer
            elif lower_shadow[i] >= 2 * body[i] and upper_shadow[i] <= 0.1 * candle_range[i] and not is_doji[i]:
                # Hammer usually occurs at bottom
                pattern_name = "Hammer"
            # Shooting Star
            elif upper_shadow[i] >= 2 * body[i] and lower_shadow[i] <= 0.1 * candle_range[i] and not is_doji[i]:
                pattern_name = "Shooting Star"
            # Inverted Hammer 
            elif upper_shadow[i] >= 1.5 * body[i] and lower_shadow[i] <= 0.1 * candle_range[i] and is_bullish[i]:
                pattern_name = "Inverted Hammer"
            # Hanging Man
            elif lower_shadow[i] >= 1.5 * body[i] and upper_shadow[i] <= 0.1 * candle_range[i] and is_bearish[i]:
                pattern_name = "Hanging Man"
            # Marubozu
            elif is_marubozu[i]:
                pattern_name = "Bullish Marubozu" if is_bullish[i] else "Bearish Marubozu"
                
            # --- 2-candle patterns ---
            # Bullish Engulfing
            elif is_bearish[i-1] and is_bullish[i] and c[i] > o[i-1] and o[i] <= c[i-1]:
                pattern_name = "Bullish Engulfing"
                start_idx = i - 1
            # Bearish Engulfing
            elif is_bullish[i-1] and is_bearish[i] and c[i] < o[i-1] and o[i] >= c[i-1]:
                pattern_name = "Bearish Engulfing"
                start_idx = i - 1
            # Harami
            elif body[i-1] > 2 * body[i] and np.maximum(o[i], c[i]) <= np.maximum(o[i-1], c[i-1]) and np.minimum(o[i], c[i]) >= np.minimum(o[i-1], c[i-1]):
                pattern_name = "Bullish Harami" if is_bullish[i] and is_bearish[i-1] else "Bearish Harami"
                start_idx = i - 1
            # Piercing Line (Bullish) or Dark Cloud Cover (Bearish)
            elif is_bearish[i-1] and is_bullish[i] and o[i] < l[i-1] and c[i] > (o[i-1] + c[i-1])/2 and c[i] <= o[i-1]:
                pattern_name = "Piercing Line"
                start_idx = i - 1
            elif is_bullish[i-1] and is_bearish[i] and o[i] > h[i-1] and c[i] < (o[i-1] + c[i-1])/2 and c[i] >= o[i-1]:
                pattern_name = "Dark Cloud Cover"
                start_idx = i - 1
            # Tweezers
            elif np.abs(l[i] - l[i-1]) / np.maximum(l[i], 1e-9) < 0.0005 and lower_shadow[i] > body[i] * 0.5:
                pattern_name = "Tweezers Bottom"
                start_idx = i - 1
            elif np.abs(h[i] - h[i-1]) / np.maximum(h[i], 1e-9) < 0.0005 and upper_shadow[i] > body[i] * 0.5:
                pattern_name = "Tweezers Top"
                start_idx = i - 1
                
            # --- 3-candle patterns ---
            if i >= 3 and pattern_name is None:
                # Morning Star / Evening Star
                # Morning: 1: Black, 2: small body, 3: White closing > midpoint of 1
                if is_bearish[i-2] and (body[i-1] < body[i-2]*0.3) and is_bullish[i] and c[i] > (o[i-2]+c[i-2])/2:
                    pattern_name = "Morning Star"
                    start_idx = i - 2
                elif is_bullish[i-2] and (body[i-1] < body[i-2]*0.3) and is_bearish[i] and c[i] < (o[i-2]+c[i-2])/2:
                    pattern_name = "Evening Star"
                    start_idx = i - 2
                # Three White Soldiers
                elif is_bullish[i-2] and is_bullish[i-1] and is_bullish[i] and body[i] > body[i-1] * 0.8:
                    pattern_name = "Three White Soldiers"
                    start_idx = i - 2
                # Three Black Crows
                elif is_bearish[i-2] and is_bearish[i-1] and is_bearish[i] and body[i] > body[i-1] * 0.8:
                    pattern_name = "Three Black Crows"
                    start_idx = i - 2

            if pattern_name:
                pat_id = f"{df['symbol'].iloc[0]}:{df['timeframe'].iloc[0]}:{pattern_name}:{i}"
                pattern_obj = DetectedPattern(
                    id=pat_id,
                    symbol=df["symbol"].iloc[0],
                    timeframe=df["timeframe"].iloc[0],
                    pattern_name=pattern_name,
                    pattern_type=self.pattern_type,
                    start_index=start_idx,
                    end_index=i,
                    start_time=str(t[start_idx]),
                    end_time=str(t[i]),
                    points=[
                        {"index": start_idx, "price": float(o[start_idx])},
                        {"index": i, "price": float(c[i])}
                    ]
                )
                
                # Validation & Scoring
                if PatternValidationEngine.validate(pattern_obj, df, ta):
                    score_res = PatternConfidenceEngine.score(pattern_obj, df, ta)
                    pattern_obj.confidence_score = score_res.confidence
                    pattern_obj.strength_score = score_res.strength
                    pattern_obj.quality_score = score_res.quality
                    pattern_obj.completion_pct = score_res.completion
                    pattern_obj.risk_notes = score_res.risk_notes
                    patterns.append(pattern_obj)

        return patterns

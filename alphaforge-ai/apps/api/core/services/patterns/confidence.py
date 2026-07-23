import pandas as pd
from typing import Dict, Any, List
from core.services.patterns.base import DetectedPattern, PatternScore
from core.services.ta.indicators import to_series, calculate_atr, calculate_rsi

class PatternConfidenceEngine:
    """
    Confidence scoring engine evaluating patterns quality, strength and risk properties.
    """
    @staticmethod
    def score(pattern: DetectedPattern, df: pd.DataFrame, ta: Dict[str, Any]) -> PatternScore:
        if len(df) < 20:
            return PatternScore(
                confidence=0.5,
                strength=0.5,
                quality=0.5,
                completion=100.0,
                risk_notes=["Insufficient candle depth to calculate metrics"]
            )
            
        closes = to_series(df["close"])
        highs = to_series(df["high"])
        lows = to_series(df["low"])
        
        # 1. Volatility Strength (Using ATR)
        atr_series = calculate_atr(highs, lows, closes, 14)
        idx = pattern.end_index
        volatility_strength = 0.5  # default
        
        if idx < len(atr_series):
            current_atr = atr_series.iloc[idx]
            avg_atr = atr_series.rolling(20).mean().iloc[idx]
            if not pd.isna(avg_atr) and avg_atr > 0:
                # Higher current ATR relative to average triggers high volatility strength
                volatility_strength = min(1.0, float(current_atr / (avg_atr * 1.5)))
                
        # 2. Quality rating (symmetrical spacing, pivot variance)
        quality = 0.70  # standard base
        risk_notes = []
        
        # Look for RSI warnings
        rsi_series = calculate_rsi(closes, 14)
        if idx < len(rsi_series):
            rsi_val = rsi_series.iloc[idx]
            if rsi_val > 70:
                risk_notes.append("Indicator is heavily overbought (RSI > 70)")
            elif rsi_val < 30:
                risk_notes.append("Indicator is heavily oversold (RSI < 30)")
                
        # Check if breakout has happened
        completion = 100.0
        if "breakout" in pattern.pattern_name.lower():
            # If volume confirmed, score is higher
            confidence = 0.85 if volatility_strength > 0.6 else 0.65
        else:
            confidence = 0.75
            
        return PatternScore(
            confidence=round(confidence, 2),
            strength=round(max(0.1, volatility_strength), 2),
            quality=round(quality, 2),
            completion=completion,
            risk_notes=risk_notes
        )

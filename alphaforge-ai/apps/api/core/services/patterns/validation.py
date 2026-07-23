import pandas as pd
from typing import Dict, Any, List
from core.services.patterns.base import DetectedPattern
from core.services.ta.indicators import to_series, calculate_sma, calculate_rsi

def validate_volume_confirmation(pattern: DetectedPattern, df: pd.DataFrame) -> bool:
    """
    Checks if volume during the pattern breakout is higher than average volume.
    """
    if len(df) < 20:
        return True
    
    vol = to_series(df["volume"])
    vol_sma = calculate_sma(vol, 20)
    
    # Get index locations
    idx = pattern.end_index
    if idx < len(vol):
        current_vol = vol.iloc[idx]
        avg_vol = vol_sma.iloc[idx]
        if not pd.isna(avg_vol) and avg_vol > 0:
            # Requires volume to be at least 1.2x of 20-period average
            return current_vol >= 1.2 * avg_vol
    return True

def validate_momentum_confirmation(pattern: DetectedPattern, df: pd.DataFrame) -> bool:
    """
    Validates momentum using RSI alignment.
    For bullish patterns, RSI should be rising or above 45.
    For bearish patterns, RSI should be falling or below 55.
    """
    if len(df) < 14:
        return True
    
    closes = to_series(df["close"])
    rsi = calculate_rsi(closes, 14)
    idx = pattern.end_index
    
    if idx < len(rsi) and idx > 1:
        current_rsi = rsi.iloc[idx]
        prev_rsi = rsi.iloc[idx - 1]
        
        is_bullish = "bullish" in pattern.pattern_name.lower() or "morning" in pattern.pattern_name.lower() or "hammer" in pattern.pattern_name.lower() or "bottom" in pattern.pattern_name.lower()
        is_bearish = "bearish" in pattern.pattern_name.lower() or "evening" in pattern.pattern_name.lower() or "shooting" in pattern.pattern_name.lower() or "top" in pattern.pattern_name.lower()

        if is_bullish:
            return current_rsi >= 40 or current_rsi > prev_rsi
        elif is_bearish:
            return current_rsi <= 60 or current_rsi < prev_rsi
            
    return True

def validate_trend_confirmation(pattern: DetectedPattern, df: pd.DataFrame) -> bool:
    """
    Ensures the pattern is not acting against the macro trend.
    Bullish patterns trigger above long-term SMA, Bearish below.
    """
    if len(df) < 50:
        return True
        
    closes = to_series(df["close"])
    sma50 = calculate_sma(closes, 50)
    idx = pattern.end_index
    
    if idx < len(sma50):
        price = closes.iloc[idx]
        trend_val = sma50.iloc[idx]
        
        if pd.isna(trend_val):
            return True
            
        is_bull = "bullish" in pattern.pattern_name.lower() or "hammer" in pattern.pattern_name.lower() or "bottom" in pattern.pattern_name.lower()
        if is_bull:
            # Bullish pattern works better if price is above or close to 50 EMA/SMA
            return price >= 0.95 * trend_val
        else:
            return price <= 1.05 * trend_val
            
    return True

class PatternValidationEngine:
    """
    Validation engine scoring confirmations checks.
    """
    @staticmethod
    def validate(pattern: DetectedPattern, df: pd.DataFrame, ta: Dict[str, Any]) -> bool:
        # Check volume, momentum, and trend alignment
        vol_ok = validate_volume_confirmation(pattern, df)
        mom_ok = validate_momentum_confirmation(pattern, df)
        trd_ok = validate_trend_confirmation(pattern, df)
        
        # Pattern is valid if at least 2 confirmations are positive
        confirmations = [vol_ok, mom_ok, trd_ok]
        passed_count = sum(1 for c in confirmations if c)
        return passed_count >= 2

"""
Market Structure Detection Module.
Detects Swing Highs, Swing Lows, Higher Highs, Higher Lows, Lower Highs, Lower Lows, and Trend Transitions.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from core.services.ta.indicators import to_series, calculate_adx

def detect_swings(high: pd.Series, low: pd.Series, window: int = 5) -> Dict[str, pd.Series]:
    """
    Detect local swing highs and swing lows.
    A candle high is a swing high if it is the highest high in [t - window, t + window].
    A candle low is a swing low if it is the lowest low in [t - window, t + window].
    """
    h = to_series(high)
    l = to_series(low)
    
    swing_highs = pd.Series(np.nan, index=h.index)
    swing_lows = pd.Series(np.nan, index=l.index)
    
    for i in range(window, len(h) - window):
        chunk_h = h.iloc[i - window : i + window + 1]
        chunk_l = l.iloc[i - window : i + window + 1]
        
        # Center index is the highest/lowest compared to window edges
        if h.iloc[i] == chunk_h.max():
            swing_highs.iloc[i] = h.iloc[i]
        if l.iloc[i] == chunk_l.min():
            swing_lows.iloc[i] = l.iloc[i]
            
    return {
        "swing_highs": swing_highs,
        "swing_lows": swing_lows
    }

def detect_market_structure(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 5) -> Dict[str, Any]:
    """
    Identifies Higher Highs (HH), Higher Lows (HL), Lower Highs (LH), Lower Lows (LL)
    along with active market structure (Bullish, Bearish, or Ranging).
    """
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    swings = detect_swings(h, l, window)
    sh = swings["swing_highs"]
    sl = swings["swing_lows"]
    
    # Store labels: 'HH', 'HL', 'LH', 'LL'
    structure_tags = pd.Series("", index=c.index)
    
    # Track trailing swings
    last_sh_price = None
    last_sl_price = None
    
    current_trend = "ranging" # bullish, bearish, ranging
    trend_history = pd.Series("ranging", index=c.index)
    
    for i in range(len(c)):
        sh_val = sh.iloc[i]
        sl_val = sl.iloc[i]
        
        # Check swing high updates
        if not np.isnan(sh_val):
            if last_sh_price is None:
                last_sh_price = sh_val
            else:
                if sh_val > last_sh_price:
                    structure_tags.iloc[i] = "HH"
                else:
                    structure_tags.iloc[i] = "LH"
                last_sh_price = sh_val
                
        # Check swing low updates
        if not np.isnan(sl_val):
            if last_sl_price is None:
                last_sl_price = sl_val
            else:
                if sl_val > last_sl_price:
                    structure_tags.iloc[i] = "HL"
                else:
                    structure_tags.iloc[i] = "LL"
                last_sl_price = sl_val
                
        # Real-time break of structure (BOS) / ChoCh trend transitions
        # If close crosses above the last verified swing high => Bullish shift
        if last_sh_price is not None and c.iloc[i] > last_sh_price:
            current_trend = "bullish"
        # If close crosses below the last verified swing low => Bearish shift
        elif last_sl_price is not None and c.iloc[i] < last_sl_price:
            current_trend = "bearish"
            
        trend_history.iloc[i] = current_trend
        
    # Trend strength index using ADX
    adx_dict = calculate_adx(h, l, c, period=14)
    adx_vals = adx_dict["adx"]
    
    trend_strength = pd.Series("Weak", index=c.index)
    trend_strength.loc[adx_vals > 20] = "Developing"
    trend_strength.loc[adx_vals > 25] = "Strong"
    trend_strength.loc[adx_vals > 40] = "Very Strong"
    
    return {
        "swing_highs": sh,
        "swing_lows": sl,
        "labels": structure_tags,
        "trend_direction": trend_history,
        "trend_strength": trend_strength,
        "adx": adx_vals
    }

"""
Supply & Demand Support and Resistance Engine.
Calculates key pricing zones including Pivot Points, Swing clusters S/R levels, and Dynamic S/R bands.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from core.services.ta.indicators import to_series, calculate_atr, calculate_ema
from core.services.ta.market_structure import detect_swings

def calculate_pivot_points(high: float, low: float, close: float, method: str = "standard") -> Dict[str, float]:
    """
    Calculate Pivot Points (Standard, Fibonacci, or Woodie) for a given trading session.
    """
    h, l, c = high, low, close
    p = 0.0
    r1, r2, r3 = 0.0, 0.0, 0.0
    s1, s2, s3 = 0.0, 0.0, 0.0
    
    if method == "standard":
        p = (h + l + c) / 3
        r1 = 2 * p - l
        s1 = 2 * p - h
        r2 = p + (h - l)
        s2 = p - (h - l)
        r3 = h + 2 * (p - l)
        s3 = l - 2 * (h - p)
    elif method == "fibonacci":
        p = (h + l + c) / 3
        r1 = p + 0.382 * (h - l)
        s1 = p - 0.382 * (h - l)
        r2 = p + 0.618 * (h - l)
        s2 = p - 0.618 * (h - l)
        r3 = p + 1.000 * (h - l)
        s3 = p - 1.000 * (h - l)
    elif method == "woodie":
        # Note: Woodie uses current open usually, but we fallback
        p = (h + l + 2 * c) / 4
        r1 = 2 * p - l
        s1 = 2 * p - h
        r2 = p + (h - l)
        s2 = p - (h - l)
        r3 = h + 2 * (p - l)
        s3 = l - 2 * (h - p)
        
    return {
        "pivot": p,
        "r1": r1,
        "r2": r2,
        "r3": r3,
        "s1": s1,
        "s2": s2,
        "s3": s3
    }

def find_sr_clusters(high: pd.Series, low: pd.Series, window: int = 5, num_bins: int = 20) -> Dict[str, List[float]]:
    """
    Find clusters of support and resistance levels.
    Groups swing highs and swing lows to identify historical high-density price regions.
    """
    h = to_series(high)
    l = to_series(low)
    
    swings = detect_swings(h, l, window)
    sh_vals = swings["swing_highs"].dropna().values
    sl_vals = swings["swing_lows"].dropna().values
    
    if len(sh_vals) == 0 or len(sl_vals) == 0:
        return {"support": [], "resistance": []}
        
    all_swings = np.concatenate([sh_vals, sl_vals])
    
    # Calculate density histogram to find clusters
    min_val, max_val = all_swings.min(), all_swings.max()
    if min_val == max_val:
        return {"support": [min_val], "resistance": [min_val]}
        
    bins = np.linspace(min_val, max_val, num_bins)
    counts, edges = np.histogram(all_swings, bins=bins)
    
    # Find active regions/bins with density above standard average counts
    mean_count = counts.mean()
    cluster_centers = []
    
    for i in range(len(counts)):
        if counts[i] > mean_count:
            center = (edges[i] + edges[i+1]) / 2
            cluster_centers.append(float(center))
            
    # Sort and split into support (below current close) and resistance (above current close)
    current_close = float(h.iloc[-1])
    supports = sorted([c for c in cluster_centers if c < current_close], reverse=True)[:3]
    resistances = sorted([c for c in cluster_centers if c >= current_close])[:3]
    
    return {
        "support": supports,
        "resistance": resistances
    }

def calculate_dynamic_sr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20, multiplier: float = 1.5) -> Dict[str, pd.Series]:
    """
    Dynamic Support & Resistance.
    Identifies trailing moving bands using EMA and ATR limits.
    """
    c = to_series(close)
    h = to_series(high)
    l = to_series(low)
    
    ema = calculate_ema(c, period)
    atr = calculate_atr(h, l, c, period)
    
    dynamic_r = ema + multiplier * atr
    dynamic_s = ema - multiplier * atr
    
    return {
        "dynamic_mid": ema,
        "dynamic_resistance": dynamic_r,
        "dynamic_support": dynamic_s
    }

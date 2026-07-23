"""
Signal Generator Engine.
Detects crossovers, overbought/oversold, breakouts, and volatility signals based on indicators series data.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional

def detect_crossover(series_a: pd.Series, series_b: pd.Series) -> pd.Series:
    """True if series_a crosses above series_b."""
    prev_a, prev_b = series_a.shift(1), series_b.shift(1)
    return (prev_a <= prev_b) & (series_a > series_b)

def detect_crossunder(series_a: pd.Series, series_b: pd.Series) -> pd.Series:
    """True if series_a crosses below series_b."""
    prev_a, prev_b = series_a.shift(1), series_b.shift(1)
    return (prev_a >= prev_b) & (series_a < series_b)

def generate_signals(
    candles: pd.DataFrame,
    indicators: Dict[str, pd.Series]
) -> List[Dict[str, Any]]:
    """
    Generate all technical alerts/signals for the latest historical state.
    Returns a list of structured signal dictionaries.
    """
    close = candles["close"]
    high = candles["high"]
    low = candles["low"]
    
    signals = []
    
    # 1. Crossovers & Crossunders (e.g. MACD & moving averages)
    if "macd" in indicators and "macd_signal" in indicators:
        macd = indicators["macd"]
        sig = indicators["macd_signal"]
        
        # MACD Bullish Crossover
        if detect_crossover(macd, sig).iloc[-1]:
            signals.append({
                "type": "crossover",
                "indicator": "MACD",
                "direction": "bullish",
                "message": "MACD line crossed above signal line"
            })
        # MACD Bearish Crossunder
        elif detect_crossunder(macd, sig).iloc[-1]:
            signals.append({
                "type": "crossunder",
                "indicator": "MACD",
                "direction": "bearish",
                "message": "MACD line crossed below signal line"
            })
            
    if "sma_fast" in indicators and "sma_slow" in indicators:
        fast = indicators["sma_fast"]
        slow = indicators["sma_slow"]
        if detect_crossover(fast, slow).iloc[-1]:
            signals.append({
                "type": "crossover",
                "indicator": "SMA",
                "direction": "bullish",
                "message": f"sma_fast crossed above sma_slow (Golden Cross)"
            })
        elif detect_crossunder(fast, slow).iloc[-1]:
            signals.append({
                "type": "crossunder",
                "indicator": "SMA",
                "direction": "bearish",
                "message": f"sma_fast crossed below sma_slow (Death Cross)"
            })

    # 2. Overbought and Oversold limits (RSI, Stochastic, Williams R)
    if "rsi" in indicators:
        rsi = indicators["rsi"]
        current_rsi = rsi.iloc[-1]
        prev_rsi = rsi.iloc[-2] if len(rsi) > 1 else current_rsi
        
        if current_rsi > 70:
            signals.append({
                "type": "overbought",
                "indicator": "RSI",
                "direction": "bearish",
                "message": f"RSI became overbought at {current_rsi:.2f}"
            })
        elif current_rsi < 30:
            signals.append({
                "type": "oversold",
                "indicator": "RSI",
                "direction": "bullish",
                "message": f"RSI became oversold at {current_rsi:.2f}"
            })
            
        # Re-entry/Cross backs
        if prev_rsi >= 70 and current_rsi < 70:
            signals.append({
                "type": "momentum_shift",
                "indicator": "RSI",
                "direction": "bearish",
                "message": "RSI crossed back below 70 (overbought exit)"
            })
        elif prev_rsi <= 30 and current_rsi > 30:
            signals.append({
                "type": "momentum_shift",
                "indicator": "RSI",
                "direction": "bullish",
                "message": "RSI crossed back above 30 (oversold exit)"
            })

    # 3. Volatility Squeeze and Expansion alerts
    if "bb_bandwidth" in indicators:
        bw = indicators["bb_bandwidth"]
        # Compression: check if bandwidth stands in the lower 20% of past 100 periods
        if len(bw) >= 100:
            past_bandwidth = bw.iloc[-100:]
            q20 = past_bandwidth.quantile(0.2)
            if bw.iloc[-1] < q20:
                signals.append({
                    "type": "volatility_compression",
                    "indicator": "Bollinger Bands",
                    "direction": "neutral",
                    "message": f"BB Squeeze detected: Current bandwidth {bw.iloc[-1]:.4f} is compressed."
                })
                
    # 4. Breakout and Breakdown levels
    if "bb_upper" in indicators and "bb_lower" in indicators:
        upper = indicators["bb_upper"]
        lower = indicators["bb_lower"]
        
        if close.iloc[-1] > upper.iloc[-1]:
            signals.append({
                "type": "breakout",
                "indicator": "Bollinger Bands",
                "direction": "bullish",
                "message": f"Price broke above Bollinger Bands upper limit {upper.iloc[-1]:.2f}"
            })
        elif close.iloc[-1] < lower.iloc[-1]:
            signals.append({
                "type": "breakdown",
                "indicator": "Bollinger Bands",
                "direction": "bearish",
                "message": f"Price broke below Bollinger Bands lower limit {lower.iloc[-1]:.2f}"
            })
            
    # Support / Resistance breakouts
    if "sr_supports" in indicators and "sr_resistances" in indicators:
        supports = indicators["sr_supports"] # list of floats
        resistances = indicators["sr_resistances"] # list of floats
        
        last_close = close.iloc[-1]
        prev_close = close.iloc[-2] if len(close) > 1 else last_close
        
        for r_lvl in resistances:
            if prev_close <= r_lvl and last_close > r_lvl:
                signals.append({
                    "type": "breakout",
                    "indicator": "Resistance Level",
                    "direction": "bullish",
                    "message": f"Price broke above key resistance level {r_lvl:.2f}"
                })
        for s_lvl in supports:
            if prev_close >= s_lvl and last_close < s_lvl:
                signals.append({
                    "type": "breakdown",
                    "indicator": "Support Level",
                    "direction": "bearish",
                    "message": f"Price broke below key support level {s_lvl:.2f}"
                })

    return signals

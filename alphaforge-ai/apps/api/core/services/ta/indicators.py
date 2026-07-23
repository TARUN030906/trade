"""
Technical Indicators Calculation Engine.
Vectorized computations using pandas and numpy for maximum performance.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Union, Tuple

def to_series(data: Union[pd.Series, np.ndarray, List[float]]) -> pd.Series:
    """Helper to convert inputs to pandas Series."""
    if isinstance(data, pd.Series):
        return data
    return pd.Series(data)

# =========================================================================
# TREND INDICATORS
# =========================================================================

def calculate_sma(close: pd.Series, period: int = 14) -> pd.Series:
    """Simple Moving Average."""
    return to_series(close).rolling(window=period).mean()

def calculate_ema(close: pd.Series, period: int = 14) -> pd.Series:
    """Exponential Moving Average."""
    return to_series(close).ewm(span=period, adjust=False).mean()

def calculate_wma(close: pd.Series, period: int = 14) -> pd.Series:
    """Weighted Moving Average."""
    s = to_series(close)
    weights = np.arange(1, period + 1)
    return s.rolling(period).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)

def calculate_hma(close: pd.Series, period: int = 14) -> pd.Series:
    """Hull Moving Average."""
    s = to_series(close)
    half_length = int(period / 2)
    sqrt_length = int(np.sqrt(period))
    
    wma_half = calculate_wma(s, half_length)
    wma_full = calculate_wma(s, period)
    
    raw_hma = 2 * wma_half - wma_full
    return calculate_wma(raw_hma, sqrt_length)

def calculate_vwma(close: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
    """Volume Weighted Moving Average."""
    c = to_series(close)
    v = to_series(volume)
    pv = c * v
    sum_pv = pv.rolling(window=period).sum()
    sum_v = v.rolling(window=period).sum()
    return sum_pv / sum_v

def calculate_ichimoku(high: pd.Series, low: pd.Series, close: pd.Series) -> Dict[str, pd.Series]:
    """Ichimoku Cloud components."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    # Tenkan-sen (Conversion Line): (9-period high + 9-period low) / 2
    tenkan = (h.rolling(9).max() + l.rolling(9).min()) / 2
    
    # Kijun-sen (Base Line): (26-period high + 26-period low) / 2
    kijun = (h.rolling(26).max() + l.rolling(26).min()) / 2
    
    # Senkou Span A (Leading Span A): (Conversion Line + Base Line) / 2
    # Plotted 26 periods ahead
    senkou_a = ((tenkan + kijun) / 2).shift(26)
    
    # Senkou Span B (Leading Span B): (52-period high + 52-period low) / 2
    # Plotted 26 periods ahead
    senkou_b = ((h.rolling(52).max() + l.rolling(52).min()) / 2).shift(26)
    
    # Chikou Span (Lagging Span): Close plotted 26 periods behind
    chikou = c.shift(-26)
    
    return {
        "tenkan": tenkan,
        "kijun": kijun,
        "senkou_a": senkou_a,
        "senkou_b": senkou_b,
        "chikou": chikou
    }

def calculate_supertrend(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 10, multiplier: float = 3.0) -> Dict[str, pd.Series]:
    """SuperTrend Indicator."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    atr = calculate_atr(h, l, c, period)
    
    # Typical Price + / - Multiplier * ATR
    hl2 = (h + l) / 2
    basic_ub = hl2 + multiplier * atr
    basic_lb = hl2 - multiplier * atr
    
    final_ub = pd.Series(0.0, index=c.index)
    final_lb = pd.Series(0.0, index=c.index)
    trend = pd.Series(1, index=c.index)  # 1 = up, -1 = down
    supertrend = pd.Series(0.0, index=c.index)
    
    # Initialize first values
    final_ub.iloc[0] = basic_ub.iloc[0]
    final_lb.iloc[0] = basic_lb.iloc[0]
    supertrend.iloc[0] = basic_ub.iloc[0]
    
    for i in range(1, len(c)):
        prev_close = c.iloc[i-1]
        prev_final_ub = final_ub.iloc[i-1]
        prev_final_lb = final_lb.iloc[i-1]
        prev_trend = trend.iloc[i-1]
        
        # Upper band adjustment
        if basic_ub.iloc[i] < prev_final_ub or prev_close > prev_final_ub:
            final_ub.iloc[i] = basic_ub.iloc[i]
        else:
            final_ub.iloc[i] = prev_final_ub
            
        # Lower band adjustment
        if basic_lb.iloc[i] > prev_final_lb or prev_close < prev_final_lb:
            final_lb.iloc[i] = basic_lb.iloc[i]
        else:
            final_lb.iloc[i] = prev_final_lb
            
        # Trend switch logic
        if prev_trend == 1:
            if c.iloc[i] < final_lb.iloc[i]:
                trend.iloc[i] = -1
                supertrend.iloc[i] = final_ub.iloc[i]
            else:
                trend.iloc[i] = 1
                supertrend.iloc[i] = final_lb.iloc[i]
        else:
            if c.iloc[i] > final_ub.iloc[i]:
                trend.iloc[i] = 1
                supertrend.iloc[i] = final_lb.iloc[i]
            else:
                trend.iloc[i] = -1
                supertrend.iloc[i] = final_ub.iloc[i]
                
    return {
        "supertrend": supertrend,
        "direction": trend
    }

def calculate_psar(high: pd.Series, low: pd.Series, step: float = 0.02, max_step: float = 0.2) -> pd.Series:
    """Parabolic SAR."""
    h = to_series(high)
    l = to_series(low)
    
    psar = pd.Series(0.0, index=h.index)
    bull = True
    af = step
    ep = h.iloc[0]
    psar.iloc[0] = l.iloc[0]
    
    for i in range(1, len(h)):
        prev_psar = psar.iloc[i-1]
        if bull:
            psar.iloc[i] = prev_psar + af * (ep - prev_psar)
            # Must not exceed lowest of past 2 periods
            psar.iloc[i] = min(psar.iloc[i], l.iloc[i-1], l.iloc[i])
            if h.iloc[i] > ep:
                ep = h.iloc[i]
                af = min(af + step, max_step)
            if l.iloc[i] < psar.iloc[i]:
                bull = False
                psar.iloc[i] = ep
                ep = l.iloc[i]
                af = step
        else:
            psar.iloc[i] = prev_psar + af * (ep - prev_psar)
            # Must not fall below highest of past 2 periods
            psar.iloc[i] = max(psar.iloc[i], h.iloc[i-1], h.iloc[i])
            if l.iloc[i] < ep:
                ep = l.iloc[i]
                af = min(af + step, max_step)
            if h.iloc[i] > psar.iloc[i]:
                bull = True
                psar.iloc[i] = ep
                ep = h.iloc[i]
                af = step
                
    return psar

def calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> Dict[str, pd.Series]:
    """Average Directional Index (ADX)."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    # True Range
    tr1 = h - l
    tr2 = (h - c.shift(1)).abs()
    tr3 = (l - c.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    atr = tr.ewm(alpha=1/period, adjust=False).mean()
    
    # Directional Movement
    up_move = h - h.shift(1)
    down_move = l.shift(1) - l
    
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
    
    plus_di = 100 * (pd.Series(plus_dm, index=c.index).ewm(alpha=1/period, adjust=False).mean() / atr)
    minus_di = 100 * (pd.Series(minus_dm, index=c.index).ewm(alpha=1/period, adjust=False).mean() / atr)
    
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, 1e-9)
    # Fill division by zero cases
    dx = dx.replace([np.inf, -np.inf], 0).fillna(0)
    
    adx = dx.ewm(alpha=1/period, adjust=False).mean()
    
    return {
        "adx": adx,
        "plus_di": pd.Series(plus_di, index=c.index),
        "minus_di": pd.Series(minus_di, index=c.index)
    }

# =========================================================================
# MOMENTUM INDICATORS
# =========================================================================

def calculate_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index."""
    s = to_series(close)
    delta = s.diff()
    
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    
    avg_gain = pd.Series(gain, index=s.index).ewm(alpha=1/period, adjust=False).mean()
    avg_loss = pd.Series(loss, index=s.index).ewm(alpha=1/period, adjust=False).mean()
    
    rs = avg_gain / avg_loss.replace(0, 1e-9)
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
    """Moving Average Convergence Divergence."""
    s = to_series(close)
    fast_ema = calculate_ema(s, fast)
    slow_ema = calculate_ema(s, slow)
    macd_line = fast_ema - slow_ema
    signal_line = calculate_ema(macd_line, signal)
    histogram = macd_line - signal_line
    return {
        "macd": macd_line,
        "signal": signal_line,
        "histogram": histogram
    }

def calculate_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, k_period: int = 14, d_period: int = 3) -> Dict[str, pd.Series]:
    """Stochastic Oscillator."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    lowest_l = l.rolling(window=k_period).min()
    highest_h = h.rolling(window=k_period).max()
    
    k = 100 * ((c - lowest_l) / (highest_h - lowest_l).replace(0, 1e-9))
    d = k.rolling(window=d_period).mean()
    
    return {
        "k": k,
        "d": d
    }

def calculate_stoch_rsi(close: pd.Series, period: int = 14, k_period: int = 3, d_period: int = 3) -> Dict[str, pd.Series]:
    """Stochastic RSI."""
    rsi = calculate_rsi(close, period)
    lowest_rsi = rsi.rolling(window=period).min()
    highest_rsi = rsi.rolling(window=period).max()
    
    k = 100 * ((rsi - lowest_rsi) / (highest_rsi - lowest_rsi).replace(0, 1e-9))
    d = k.rolling(window=d_period).mean()
    
    return {
        "stoch_rsi_k": k,
        "stoch_rsi_d": d
    }

def calculate_cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    """Commodity Channel Index."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    tp = (h + l + c) / 3
    tp_sma = tp.rolling(window=period).mean()
    # Mean Absolute Deviation
    mad = tp.rolling(window=period).apply(lambda x: np.mean(np.abs(x - np.mean(x))), raw=True)
    
    cci = (tp - tp_sma) / (0.015 * mad.replace(0, 1e-9))
    return cci

def calculate_roc(close: pd.Series, period: int = 12) -> pd.Series:
    """Rate of Change."""
    c = to_series(close)
    shifted = c.shift(period)
    return 100 * (c - shifted) / shifted.replace(0, 1e-9)

def calculate_momentum(close: pd.Series, period: int = 10) -> pd.Series:
    """Absolute Momentum."""
    c = to_series(close)
    return c - c.shift(period)

def calculate_williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Williams %R."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    highest_h = h.rolling(window=period).max()
    lowest_l = l.rolling(window=period).min()
    
    r = -100 * ((highest_h - c) / (highest_h - lowest_l).replace(0, 1e-9))
    return r

# =========================================================================
# VOLATILITY INDICATORS
# =========================================================================

def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Average True Range (ATR)."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    
    tr1 = h - l
    tr2 = (h - c.shift(1)).abs()
    tr3 = (l - c.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # Wilder's smoothing/EMA format
    return tr.ewm(alpha=1/period, adjust=False).mean()

def calculate_bollinger_bands(close: pd.Series, period: int = 20, num_std: float = 2.0) -> Dict[str, pd.Series]:
    """Bollinger Bands."""
    c = to_series(close)
    mid = calculate_sma(c, period)
    std = c.rolling(window=period).std()
    
    upper = mid + num_std * std
    lower = mid - num_std * std
    
    return {
        "middle": mid,
        "upper": upper,
        "lower": lower,
        "bandwidth": (upper - lower) / mid.replace(0, 1e-9)
    }

def calculate_keltner_channels(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20, multiplier: float = 2.0) -> Dict[str, pd.Series]:
    """Keltner Channels."""
    c = to_series(close)
    h = to_series(high)
    l = to_series(low)
    
    mid = calculate_ema(c, period)
    atr = calculate_atr(h, l, c, period)
    
    upper = mid + multiplier * atr
    lower = mid - multiplier * atr
    
    return {
        "middle": mid,
        "upper": upper,
        "lower": lower
    }

def calculate_donchian_channels(high: pd.Series, low: pd.Series, period: int = 20) -> Dict[str, pd.Series]:
    """Donchian Channels."""
    h = to_series(high)
    l = to_series(low)
    
    upper = h.rolling(window=period).max()
    lower = l.rolling(window=period).min()
    middle = (upper + lower) / 2
    
    return {
        "upper": upper,
        "lower": lower,
        "middle": middle
    }

def calculate_stddev(close: pd.Series, period: int = 14) -> pd.Series:
    """Standard Deviation."""
    return to_series(close).rolling(window=period).std()

# =========================================================================
# VOLUME INDICATORS
# =========================================================================

def calculate_obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """On-Balance Volume (OBV)."""
    c = to_series(close)
    v = to_series(volume)
    
    direction = np.sign(c.diff().fillna(0.0))
    obv = (direction * v).cumsum()
    return obv

def calculate_vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
    """Volume Weighted Average Price (VWAP)."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    v = to_series(volume)
    
    typical_price = (h + l + c) / 3
    tp_v = typical_price * v
    
    # Cumulative typical price * volume divided by cumulative volume
    return tp_v.cumsum() / v.cumsum().replace(0, 1e-9)

def calculate_cmf(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 21) -> pd.Series:
    """Chaikin Money Flow (CMF)."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    v = to_series(volume)
    
    # Money Flow Multiplier
    mf_mult = ((c - l) - (h - c)) / (h - l).replace(0, 1e-9)
    mf_volume = mf_mult * v
    
    cmf = mf_volume.rolling(window=period).sum() / v.rolling(window=period).sum().replace(0, 1e-9)
    return cmf

def calculate_mfi(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
    """Money Flow Index (MFI)."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    v = to_series(volume)
    
    typical_price = (h + l + c) / 3
    raw_money_flow = typical_price * v
    
    diff = typical_price.diff()
    
    pos_flow = np.where(diff > 0, raw_money_flow, 0.0)
    neg_flow = np.where(diff < 0, raw_money_flow, 0.0)
    
    pos_sum = pd.Series(pos_flow, index=c.index).rolling(window=period).sum()
    neg_sum = pd.Series(neg_flow, index=c.index).rolling(window=period).sum()
    
    money_ratio = pos_sum / neg_sum.replace(0, 1e-9)
    mfi = 100 - (100 / (1 + money_ratio))
    return mfi

def calculate_volume_osc(volume: pd.Series, fast: int = 5, slow: int = 10) -> pd.Series:
    """Volume Oscillator."""
    v = to_series(volume)
    fast_ema = calculate_ema(v, fast)
    slow_ema = calculate_ema(v, slow)
    return 100 * (fast_ema - slow_ema) / slow_ema.replace(0, 1e-9)

def calculate_ad(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
    """Accumulation/Distribution (A/D) line."""
    h = to_series(high)
    l = to_series(low)
    c = to_series(close)
    v = to_series(volume)
    
    money_flow_multiplier = ((c - l) - (h - c)) / (h - l).replace(0, 1e-9)
    money_flow_volume = money_flow_multiplier * v
    return money_flow_volume.cumsum()

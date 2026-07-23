"""
Technical Analysis Pipeline and Indicator Registry.
Manages symbol buffers, processes TA calculations, handles caching, and registers indicators configurations.
"""
import json
import logging
import pandas as pd
from typing import Dict, Any, List, Optional
from redis_client import get_redis_client

from core.services.ta.indicators import (
    calculate_sma, calculate_ema, calculate_wma, calculate_hma, calculate_vwma,
    calculate_ichimoku, calculate_supertrend, calculate_psar, calculate_adx,
    calculate_rsi, calculate_macd, calculate_stochastic, calculate_stoch_rsi,
    calculate_cci, calculate_roc, calculate_momentum, calculate_williams_r,
    calculate_atr, calculate_bollinger_bands, calculate_keltner_channels,
    calculate_donchian_channels, calculate_stddev, calculate_obv, calculate_vwap,
    calculate_cmf, calculate_mfi, calculate_volume_osc, calculate_ad
)
from core.services.ta.market_structure import detect_market_structure
from core.services.ta.supply_demand import find_sr_clusters, calculate_dynamic_sr, calculate_pivot_points
from core.services.ta.signals import generate_signals

logger = logging.getLogger(__name__)

# =========================================================================
# INDICATOR REGISTRY
# =========================================================================
INDICATOR_REGISTRY = {
    "sma": {"name": "Simple Moving Average", "category": "trend", "params": {"period": 14}},
    "ema": {"name": "Exponential Moving Average", "category": "trend", "params": {"period": 14}},
    "wma": {"name": "Weighted Moving Average", "category": "trend", "params": {"period": 14}},
    "hma": {"name": "Hull Moving Average", "category": "trend", "params": {"period": 14}},
    "vwma": {"name": "Volume Weighted Moving Average", "category": "trend", "params": {"period": 14}},
    "ichimoku": {"name": "Ichimoku Cloud", "category": "trend", "params": {}},
    "supertrend": {"name": "SuperTrend", "category": "trend", "params": {"period": 10, "multiplier": 3.0}},
    "psar": {"name": "Parabolic SAR", "category": "trend", "params": {"step": 0.02, "max_step": 0.2}},
    "adx": {"name": "Average Directional Index", "category": "trend", "params": {"period": 14}},
    
    "rsi": {"name": "Relative Strength Index", "category": "momentum", "params": {"period": 14}},
    "macd": {"name": "MACD", "category": "momentum", "params": {"fast": 12, "slow": 26, "signal": 9}},
    "stochastic": {"name": "Stochastic Oscillator", "category": "momentum", "params": {"k_period": 14, "d_period": 3}},
    "stoch_rsi": {"name": "Stochastic RSI", "category": "momentum", "params": {"period": 14, "k_period": 3, "d_period": 3}},
    "cci": {"name": "Commodity Channel Index", "category": "momentum", "params": {"period": 20}},
    "roc": {"name": "Rate of Change", "category": "momentum", "params": {"period": 12}},
    "momentum": {"name": "Momentum", "category": "momentum", "params": {"period": 10}},
    "williams_r": {"name": "Williams %R", "category": "momentum", "params": {"period": 14}},
    
    "atr": {"name": "Average True Range", "category": "volatility", "params": {"period": 14}},
    "bollinger": {"name": "Bollinger Bands", "category": "volatility", "params": {"period": 20, "num_std": 2.0}},
    "keltner": {"name": "Keltner Channels", "category": "volatility", "params": {"period": 20, "multiplier": 2.0}},
    "donchian": {"name": "Donchian Channels", "category": "volatility", "params": {"period": 20}},
    "stddev": {"name": "Standard Deviation", "category": "volatility", "params": {"period": 14}},
    
    "obv": {"name": "On-Balance Volume", "category": "volume", "params": {}},
    "vwap": {"name": "Volume Weighted Average Price", "category": "volume", "params": {}},
    "cmf": {"name": "Chaikin Money Flow", "category": "volume", "params": {"period": 21}},
    "mfi": {"name": "Money Flow Index", "category": "volume", "params": {"period": 14}},
    "volume_osc": {"name": "Volume Oscillator", "category": "volume", "params": {"fast": 5, "slow": 10}},
    "ad_line": {"name": "Accumulation/Distribution Line", "category": "volume", "params": {}}
}

class TechnicalAnalysisPipeline:
    """
    Central pipeline that holds historical OHLC states, calculates indicators lists,
    detects structures and signals, and caches/fetches state objects via Redis.
    """
    def __init__(self):
        # In-memory buffer of OHLC candles: key is f"{symbol}:{timeframe}"
        self.buffers: Dict[str, pd.DataFrame] = {}
        self.redis = get_redis_client()

    def ingest_candles(self, symbol: str, timeframe: str, df: pd.DataFrame):
        """
        Store candle lists inside memory queues. Keep maximum of 500 records to
        avoid memory leakages while maintaining enough depth for ema200/sma200.
        """
        key = f"{symbol.upper()}:{timeframe}"
        if df.empty:
            return
            
        # Ensure correct ascending order by timestamp
        df = df.sort_values(by="timestamp").copy()
        
        if key in self.buffers:
            existing = self.buffers[key]
            # Merge new rows on timestamp column
            combined = pd.concat([existing, df]).drop_duplicates(subset=["timestamp"])
            combined = combined.sort_values(by="timestamp").tail(500)
            self.buffers[key] = combined
        else:
            self.buffers[key] = df.tail(500)

    def run_calculations(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """
        Run the vectorized math calculation engine across active symbols buffers.
        Resolves trend strength, supply/demand channels, momentum metrics and signals.
        """
        key = f"{symbol.upper()}:{timeframe}"
        if key not in self.buffers or len(self.buffers[key]) < 2:
            return None
            
        candles = self.buffers[key]
        c = candles["close"]
        h = candles["high"]
        l = candles["low"]
        v = candles["volume"]
        t = candles["timestamp"]
        
        # 1. Base Indicators calculations
        indicators: Dict[str, pd.Series] = {}
        indicators["sma_fast"] = calculate_sma(c, 14)
        indicators["sma_slow"] = calculate_sma(c, 50)
        indicators["sma_200"] = calculate_sma(c, 200)
        
        indicators["ema"] = calculate_ema(c, 14)
        indicators["wma"] = calculate_wma(c, 14)
        indicators["hma"] = calculate_hma(c, 14)
        indicators["vwma"] = calculate_vwma(c, v, 14)
        
        ichimoku = calculate_ichimoku(h, l, c)
        indicators["tenkan"] = ichimoku["tenkan"]
        indicators["kijun"] = ichimoku["kijun"]
        indicators["senkou_a"] = ichimoku["senkou_a"]
        indicators["senkou_b"] = ichimoku["senkou_b"]
        
        st = calculate_supertrend(h, l, c)
        indicators["supertrend"] = st["supertrend"]
        indicators["supertrend_dir"] = st["direction"]
        
        indicators["psar"] = calculate_psar(h, l)
        
        adx_dict = calculate_adx(h, l, c)
        indicators["adx"] = adx_dict["adx"]
        indicators["plus_di"] = adx_dict["plus_di"]
        indicators["minus_di"] = adx_dict["minus_di"]
        
        indicators["rsi"] = calculate_rsi(c, 14)
        
        macd_dict = calculate_macd(c)
        indicators["macd"] = macd_dict["macd"]
        indicators["macd_signal"] = macd_dict["signal"]
        indicators["macd_hist"] = macd_dict["histogram"]
        
        stoch = calculate_stochastic(h, l, c)
        indicators["stoch_k"] = stoch["k"]
        indicators["stoch_d"] = stoch["d"]
        
        stoch_rsi = calculate_stoch_rsi(c)
        indicators["stoch_rsi_k"] = stoch_rsi["stoch_rsi_k"]
        indicators["stoch_rsi_d"] = stoch_rsi["stoch_rsi_d"]
        
        indicators["cci"] = calculate_cci(h, l, c)
        indicators["roc"] = calculate_roc(c)
        indicators["momentum"] = calculate_momentum(c)
        indicators["williams_r"] = calculate_williams_r(h, l, c)
        
        indicators["atr"] = calculate_atr(h, l, c)
        
        bb = calculate_bollinger_bands(c)
        indicators["bb_upper"] = bb["upper"]
        indicators["bb_lower"] = bb["lower"]
        indicators["bb_middle"] = bb["middle"]
        indicators["bb_bandwidth"] = bb["bandwidth"]
        
        kc = calculate_keltner_channels(h, l, c)
        indicators["kc_upper"] = kc["upper"]
        indicators["kc_lower"] = kc["lower"]
        indicators["kc_middle"] = kc["middle"]
        
        dc = calculate_donchian_channels(h, l)
        indicators["dc_upper"] = dc["upper"]
        indicators["dc_lower"] = dc["lower"]
        indicators["dc_middle"] = dc["middle"]
        
        indicators["stddev"] = calculate_stddev(c)
        
        indicators["obv"] = calculate_obv(c, v)
        indicators["vwap"] = calculate_vwap(h, l, c, v)
        indicators["cmf"] = calculate_cmf(h, l, c, v)
        indicators["mfi"] = calculate_mfi(h, l, c, v)
        indicators["volume_osc"] = calculate_volume_osc(v)
        indicators["ad_line"] = calculate_ad(h, l, c, v)
        
        # 2. Market Structure & Swings
        struct = detect_market_structure(h, l, c)
        
        # 3. Supply & Demand (Support / Resistance / Pivots)
        pivots = calculate_pivot_points(float(h.iloc[-1]), float(l.iloc[-1]), float(c.iloc[-1]), "standard")
        sr_zones = find_sr_clusters(h, l)
        dynamic_sr = calculate_dynamic_sr(h, l, c)
        
        # Inject supports/resistances lists directly inside indicators dictionary so Signal Generator can capture them
        indicators["sr_supports"] = pd.Series([sr_zones["support"]] * len(c), index=c.index)
        indicators["sr_resistances"] = pd.Series([sr_zones["resistance"]] * len(c), index=c.index)

        # 4. Signal Generator
        signals = generate_signals(candles, indicators)
        
        # 5. Extract latest row data to output dictionary
        latest_idx = -1
        indicators_serialized = {}
        for k, v_series in indicators.items():
            if isinstance(v_series, pd.Series):
                val = v_series.iloc[latest_idx]
                if isinstance(val, list):
                    # Handle raw horizontal support/resistance levels list format
                    indicators_serialized[k] = val
                else:
                    # Replace NaN values with None for safety
                    indicators_serialized[k] = None if pd.isna(val) else float(val)

        # Format struct/pivots output
        result_payload = {
            "symbol": symbol.upper(),
            "timeframe": timeframe,
            "timestamp": t.iloc[latest_idx] if isinstance(t.iloc[latest_idx], str) else str(t.iloc[latest_idx]),
            "ohlc": {
                "open": float(candles["open"].iloc[latest_idx]),
                "high": float(h.iloc[latest_idx]),
                "low": float(l.iloc[latest_idx]),
                "close": float(c.iloc[latest_idx]),
                "volume": float(v.iloc[latest_idx])
            },
            "indicators": indicators_serialized,
            "market_structure": {
                "swing_high": None if pd.isna(struct["swing_highs"].iloc[latest_idx]) else float(struct["swing_highs"].iloc[latest_idx]),
                "swing_low": None if pd.isna(struct["swing_lows"].iloc[latest_idx]) else float(struct["swing_lows"].iloc[latest_idx]),
                "pattern_label": str(struct["labels"].iloc[latest_idx]),
                "trend_direction": str(struct["trend_direction"].iloc[latest_idx]),
                "trend_strength": str(struct["trend_strength"].iloc[latest_idx])
            },
            "supply_demand": {
                "pivots": pivots,
                "static_support": sr_zones["support"],
                "static_resistance": sr_zones["resistance"],
                "dynamic_support": None if pd.isna(dynamic_sr["dynamic_support"].iloc[latest_idx]) else float(dynamic_sr["dynamic_support"].iloc[latest_idx]),
                "dynamic_resistance": None if pd.isna(dynamic_sr["dynamic_resistance"].iloc[latest_idx]) else float(dynamic_sr["dynamic_resistance"].iloc[latest_idx]),
            },
            "signals": signals
        }
        
        # 6. Cache calculations in Redis
        cache_key = f"ta:indicators:{symbol.upper()}:{timeframe}"
        try:
            self.redis.set(cache_key, json.dumps(result_payload))
        except Exception as e:
            logger.error(f"Error caching TA indicators in Redis: {e}")
            
        return result_payload

    def get_latest_indicators(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """
        Pull cached TA computation snapshot directly from Redis.
        """
        cache_key = f"ta:indicators:{symbol.upper()}:{timeframe}"
        try:
            cached = self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.error(f"Error retrieving cached TA indicators: {e}")
        return None

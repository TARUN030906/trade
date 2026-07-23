import numpy as np
import pandas as pd
from typing import Dict

class FeatureExtractionEngine:
    """
    Extracts features for market regime classification based on OHLCV history
    and external news/sentiment information.
    """
    def extract_features(self, df: pd.DataFrame, news_sentiment: float = 0.0) -> Dict[str, float]:
        """
        Extracts various regime features from a pandas DataFrame of OHLCV data.
        df columns must include: 'open', 'high', 'low', 'close', 'volume'
        """
        if df.empty or len(df) < 20:
            return {
                "trend_direction": 0.0,
                "trend_strength": 0.0,
                "momentum": 0.0,
                "volatility": 0.0,
                "volume_ratio": 1.0,
                "news_sentiment": news_sentiment,
                "pattern_density": 0.0,
                "support_resistance_proximity": 0.5
            }
            
        close = df['close']
        high = df['high']
        low = df['low']
        volume = df['volume']

        # 1. Trend Direction (-1.0 to 1.0)
        # Based on EMAs: EMA(9) vs EMA(21) vs EMA(50)
        ema_9 = close.ewm(span=9, adjust=False).mean()
        ema_21 = close.ewm(span=21, adjust=False).mean()
        ema_50 = close.ewm(span=50, adjust=False).mean()
        
        last_close = close.iloc[-1]
        last_ema9 = ema_9.iloc[-1]
        last_ema21 = ema_21.iloc[-1]
        last_ema50 = ema_50.iloc[-1]
        
        if last_close > last_ema9 > last_ema21 > last_ema50:
            trend_dir = 1.0
        elif last_close < last_ema9 < last_ema21 < last_ema50:
            trend_dir = -1.0
        elif last_ema9 > last_ema21:
            trend_dir = 0.5
        elif last_ema9 < last_ema21:
            trend_dir = -0.5
        else:
            trend_dir = 0.0

        # 2. Trend Strength (0.0 to 1.0)
        # Standard ADX calculation
        high_diff = high.diff()
        low_diff = low.shift(1) - low
        
        plus_dm = pd.Series(0.0, index=df.index)
        minus_dm = pd.Series(0.0, index=df.index)
        
        for idx in range(1, len(df)):
            hd = high_diff.iloc[idx]
            ld = low_diff.iloc[idx]
            p_dm = hd if (not pd.isna(hd) and hd > 0) else 0.0
            m_dm = ld if (not pd.isna(ld) and ld > 0) else 0.0
            
            if p_dm > m_dm:
                plus_dm.iloc[idx] = p_dm
            elif m_dm > p_dm:
                minus_dm.iloc[idx] = m_dm
        
        tr1 = high - low
        tr2 = (high - close.shift(1)).abs()
        tr3 = (low - close.shift(1)).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        tr_smooth = tr.rolling(window=14).sum()
        plus_di = 100 * (plus_dm.rolling(window=14).sum() / (tr_smooth + 1e-9))
        minus_di = 100 * (minus_dm.rolling(window=14).sum() / (tr_smooth + 1e-9))
        
        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-9)
        adx = dx.rolling(window=14).mean().fillna(0.0).iloc[-1]
        trend_strength = min(adx / 100.0, 1.0)

        # 3. Momentum (-1.0 to 1.0)
        # RSI 14 normalized
        delta = close.diff()
        gain = delta.copy()
        loss = delta.copy()
        gain[gain < 0] = 0
        loss[loss > 0] = 0
        loss = loss.abs()
        
        avg_gain = gain.rolling(window=14).mean()
        avg_loss = loss.rolling(window=14).mean()
        rs = avg_gain / (avg_loss + 1e-9)
        rsi = 100 - (100 / (1 + rs))
        rsi_val = rsi.fillna(50.0).iloc[-1]
        # Normalize to -1.0 to 1.0 (50 is 0.0, 100 is 1.0, 0 is -1.0)
        momentum = (rsi_val - 50.0) / 50.0

        # 4. Volatility (0.0 to 1.0)
        # ATR / Close price relative ratio (historical normalizer)
        atr = tr.rolling(window=14).mean()
        atr_val = atr.fillna(0.0).iloc[-1]
        volatility = min(atr_val / (last_close + 1e-9) * 10.0, 1.0) # Scale it

        # 5. Volume Ratio (0.0 to 3.0+)
        # Current volume / 20-period average volume
        avg_volume = volume.rolling(window=20).mean()
        vol_avg = avg_volume.fillna(1.0).iloc[-1]
        volume_ratio = volume.iloc[-1] / vol_avg if vol_avg > 0 else 1.0

        # 6. Pattern Density (0.0 to 1.0)
        # Standand deviation breakout density or candlestick density
        body_sizes = (close - df['open']).abs()
        ranges = high - low
        large_body_count = (body_sizes > 0.7 * (ranges + 1e-9)).iloc[-10:].sum()
        pattern_density = min(large_body_count / 10.0, 1.0)

        # 7. Support/Resistance Proximity (0.0 to 1.0)
        # Relative location inside recent 20-period Min-Max channel
        min_20 = low.rolling(window=20).min().iloc[-1]
        max_20 = high.rolling(window=20).max().iloc[-1]
        channel_range = max_20 - min_20
        if channel_range > 0:
            prox = (last_close - min_20) / channel_range
        else:
            prox = 0.5
        
        return {
            "trend_direction": float(trend_dir),
            "trend_strength": float(trend_strength),
            "momentum": float(momentum),
            "volatility": float(volatility),
            "volume_ratio": float(volume_ratio),
            "news_sentiment": float(news_sentiment),
            "pattern_density": float(pattern_density),
            "support_resistance_proximity": float(prox)
        }

feature_extraction_engine = FeatureExtractionEngine()

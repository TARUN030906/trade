import sys
import os
import pytest
import pandas as pd
import numpy as np

# Adjust imports path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from core.services.ta.indicators import calculate_sma, calculate_ema, calculate_rsi, calculate_macd, calculate_bollinger_bands
from core.services.ta.market_structure import detect_swings, detect_market_structure
from core.services.ta.supply_demand import calculate_pivot_points, find_sr_clusters, calculate_dynamic_sr
from core.services.ta.pipeline import TechnicalAnalysisPipeline, INDICATOR_REGISTRY

def test_indicators_math():
    # Construct mock pandas Series
    prices = pd.Series([10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0])
    
    # 1. Test SMA
    sma = calculate_sma(prices, 3)
    assert len(sma) == 10
    assert sma.iloc[2] == pytest.approx(11.0) # (10 + 11 + 12)/3
    
    # 2. Test EMA
    ema = calculate_ema(prices, 3)
    assert len(ema) == 10
    assert not pd.isna(ema.iloc[9])
    
    # 3. Test RSI
    rsi = calculate_rsi(prices, 3)
    assert len(rsi) == 10
    
    # 4. Test Bollinger Bands
    res = calculate_bollinger_bands(prices, 3, 2.0)
    upper, middle, lower = res["upper"], res["middle"], res["lower"]
    assert len(upper) == 10
    assert upper.iloc[2] > middle.iloc[2]

def test_market_structure():
    # Construct turning peaks
    highs = pd.Series([10.0, 12.0, 10.0, 14.0, 11.0, 18.0, 15.0])
    lows = pd.Series([8.0, 9.0, 7.0, 11.0, 9.0, 14.0, 12.0])
    closes = pd.Series([9.0, 11.0, 8.0, 13.0, 10.0, 16.0, 14.0])
    
    swings = detect_swings(highs, lows, 1)
    assert len(swings["swing_highs"]) == len(highs)
    
    structure = detect_market_structure(highs, lows, closes, 1)
    assert len(structure["labels"]) == len(highs)
    assert "trend_direction" in structure

def test_supply_demand():
    high = 18.0
    low = 14.0
    close = 16.0
    
    pivots = calculate_pivot_points(high, low, close)
    assert "r1" in pivots
    assert "s1" in pivots
    assert pivots["pivot"] > 0

def test_ta_pipeline_registry():
    assert "sma" in INDICATOR_REGISTRY
    assert INDICATOR_REGISTRY["sma"]["category"] == "trend"
    
    pipeline = TechnicalAnalysisPipeline()
    # Ingest a mock candle dataframe
    candle = {
        "timestamp": ["2026-07-20T10:00:00Z"],
        "open": [100.0],
        "high": [105.0],
        "low": [98.0],
        "close": [102.0],
        "volume": [1200.0]
    }
    df = pd.DataFrame(candle)
    # Load into buffers
    pipeline.ingest_candles("TEST_VAL", "1m", df)
    
    key = "TEST_VAL:1m"
    history = pipeline.buffers.get(key)
    assert len(history) == 1

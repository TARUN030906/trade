import sys
import os
import pytest
import pandas as pd
import numpy as np

# Adjust imports path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from core.services.patterns.base import DetectedPattern, PatternType
from core.services.patterns.registry import pattern_registry
from core.services.patterns.engine import pattern_engine
from core.services.patterns.plugins.candlesticks import CandlestickPatternsPlugin
from core.services.patterns.plugins.chart_patterns import ChartPatternsPlugin
from core.services.patterns.plugins.breakouts import BreakoutPatternsPlugin


def test_registry_loading():
    # Verify plugins were registered by core engine setup
    plugins = pattern_registry.get_all_plugins()
    assert len(plugins) >= 4
    
    candlesticks = pattern_registry.get_plugin("Candlesticks")
    assert candlesticks is not None
    assert candlesticks.pattern_type == PatternType.CANDLESTICK


def test_candlestick_formations():
    plugin = CandlestickPatternsPlugin()
    
    # 1. Construct a dataframe containing a Doji (open == close)
    df_doji = pd.DataFrame({
        "timestamp": ["2026-07-20T10:00:00Z"] * 6,
        "symbol": ["TEST"] * 6,
        "timeframe": ["1m"] * 6,
        "open": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0],
        "high": [12.0, 12.0, 12.0, 12.0, 12.0, 12.0],
        "low": [8.0, 8.0, 8.0, 8.0, 8.0, 8.0],
        "close": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0],
        "volume": [100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
    })
    
    patterns = plugin.detect(df_doji, {})
    assert len(patterns) > 0
    assert any(p.pattern_name == "Doji" for p in patterns)


def test_double_top_detection():
    plugin = ChartPatternsPlugin()
    
    # Construct a Double Top geometry (two peaks separated by a trough, then breakout down)
    highs =  [10, 15, 10, 15, 10, 8]
    lows =   [8,  12,  8, 12,  8, 6]
    closes = [9,  14,  9, 14,  9, 7]
    opens =  [9,  13,  9, 13,  9, 8]
    
    df = pd.DataFrame({
        "timestamp": [f"2026-07-20T10:0{i}:00Z" for i in range(len(highs))],
        "symbol": ["TEST"] * len(highs),
        "timeframe": ["1m"] * len(highs),
        "open": opens,
        "high": highs,
        "low": lows,
        "close": closes,
        "volume": [100.0] * len(highs)
    })
    
    patterns = plugin.detect(df, {})
    # Should detect Double Top
    assert len(patterns) > 0
    assert any(p.pattern_name == "Double Top" for p in patterns)


def test_volume_breakout():
    plugin = BreakoutPatternsPlugin()
    
    # Construct volume indices where last candle is massive volume spike (300) relative to previous 100 avg
    df = pd.DataFrame({
        "timestamp": [f"2026-07-20T10:0{i}:00Z" for i in range(25)],
        "symbol": ["TEST"] * 25,
        "timeframe": ["1m"] * 25,
        "open": [10.0] * 25,
        "high": [11.0] * 25,
        "low": [9.0] * 25,
        "close": [10.0] * 25,
        "volume": [10.0] * 24 + [35.0]  # last candle is > 2.0x standard volume avg
    })
    
    # Run detect
    patterns = plugin.detect(df, {})
    assert len(patterns) > 0
    assert any(p.pattern_name == "Volume Breakout" for p in patterns)

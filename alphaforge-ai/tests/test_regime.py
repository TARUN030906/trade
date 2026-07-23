import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient

from core.services.regime.models import MarketRegimeType, TransitionState, RegimeSnapshot
from core.services.regime.features import feature_extraction_engine
from core.services.regime.classifier import regime_classifier
from core.services.regime.fusion import evidence_fusion_engine
from core.services.regime.transitions import transition_detector
from core.services.regime.timeline import regime_timeline_manager
from core.services.regime.service import market_regime_service
from main import app

client = TestClient(app)

@pytest.fixture
def bullish_ohlcv():
    """Generates an upward trending price series."""
    dates = pd.date_range("2026-07-01", periods=30)
    prices = [100.0 + i * 2.0 for i in range(30)]  # Uptrend from 100 to 160
    return pd.DataFrame({
        "open": prices,
        "high": [p + 1.0 for p in prices],
        "low": [p - 1.0 for p in prices],
        "close": [p + 0.5 for p in prices],
        "volume": [1000 + i * 50 for i in range(30)]
    }, index=dates)

@pytest.fixture
def sideways_ohlcv():
    """Generates a ranging price series."""
    dates = pd.date_range("2026-07-01", periods=30)
    prices = [100.0 + (i % 3 - 1) * 0.5 for i in range(30)]  # Sideways oscillations
    return pd.DataFrame({
        "open": prices,
        "high": [p + 0.5 for p in prices],
        "low": [p - 0.5 for p in prices],
        "close": prices,
        "volume": [1000 for _ in range(30)]
    }, index=dates)

def test_feature_extraction_bullish(bullish_ohlcv):
    features = feature_extraction_engine.extract_features(bullish_ohlcv)
    assert features["trend_direction"] > 0
    assert features["volume_ratio"] >= 0.0
    assert -1.0 <= features["momentum"] <= 1.0

def test_feature_extraction_sideways(sideways_ohlcv):
    features = feature_extraction_engine.extract_features(sideways_ohlcv)
    assert features["trend_strength"] < 0.35

def test_regime_classification_logic():
    # Bullish features
    features = {
        "trend_direction": 1.0,
        "trend_strength": 0.5,
        "momentum": 0.6,
        "volatility": 0.1,
        "volume_ratio": 1.2,
        "news_sentiment": 0.4,
        "pattern_density": 0.1,
        "support_resistance_proximity": 0.8
    }
    regime, supporting, conflicting = regime_classifier.classify(features)
    assert regime == MarketRegimeType.STRONG_UPTREND
    assert len(supporting) > 0

    # High Volatility features
    features_vol = {
        "trend_direction": 0.0,
        "trend_strength": 0.1,
        "momentum": 0.0,
        "volatility": 0.8,
        "volume_ratio": 2.0,
        "news_sentiment": 0.0,
        "pattern_density": 0.2,
        "support_resistance_proximity": 0.5
    }
    regime_vol, _, _ = regime_classifier.classify(features_vol)
    assert regime_vol == MarketRegimeType.HIGH_VOLATILITY

def test_evidence_fusion_engine():
    features = {
        "trend_direction": 1.0,
        "trend_strength": 0.6,
        "momentum": 0.7,
        "volatility": 0.1,
        "volume_ratio": 1.5,
        "news_sentiment": 0.5,
        "pattern_density": 0.1,
        "support_resistance_proximity": 0.8
    }
    confidence, supporting, conflicting = evidence_fusion_engine.compute_confidence(features, MarketRegimeType.STRONG_UPTREND)
    assert confidence > 0.7
    assert "EMA trend direction is bullish" in supporting
    assert len(conflicting) == 0

def test_transition_detector():
    state1 = transition_detector.detect_transition(MarketRegimeType.SIDEWAYS, MarketRegimeType.STRONG_UPTREND)
    assert state1 == TransitionState.TREND_ACCELERATION

    state2 = transition_detector.detect_transition(MarketRegimeType.STRONG_UPTREND, MarketRegimeType.SIDEWAYS)
    assert state2 == TransitionState.TREND_WEAKENING

    state3 = transition_detector.detect_transition(MarketRegimeType.LOW_VOLATILITY, MarketRegimeType.HIGH_VOLATILITY)
    assert state3 == TransitionState.VOLATILITY_EXPANSION

def test_regime_persistence_endpoints(bullish_ohlcv):
    # Save a test snapshot
    snapshot = market_regime_service.evaluate_regime("RELIANCE", "1D", bullish_ohlcv, news_sentiment=0.6)
    assert snapshot.instrument == "RELIANCE"
    assert snapshot.timeframe == "1D"
    assert snapshot.confidence > 0.0
    
    # Check REST snapshot read API
    response = client.get("/regime/snapshot?instrument=RELIANCE&timeframe=1D")
    assert response.status_code == 200
    data = response.json()
    assert data["instrument"] == "RELIANCE"
    assert data["timeframe"] == "1D"
    
    # Check History REST API
    hist_resp = client.get("/regime/history?instrument=RELIANCE&timeframe=1D&limit=5")
    assert hist_resp.status_code == 200
    assert len(hist_resp.json()) > 0

    # Check Transitions REST API
    trans_resp = client.get("/regime/transitions?instrument=RELIANCE&timeframe=1D&limit=5")
    assert trans_resp.status_code == 200

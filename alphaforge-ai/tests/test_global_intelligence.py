import pytest
import uuid
import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock

from core.models.global_intelligence import UniversalAssetRegistry, GlobalMarketSnapshot
from core.services.global_intel.normalization import CurrencyNormalizationEngine
from core.services.global_intel.cross_asset_analytics import CrossAssetAnalyticsEngine
from core.services.global_intel.alternative_data import AlternativeDataManager
from core.services.global_intel.microstructure import MarketMicrostructureEngine
from core.services.global_intel.exposure import GlobalExposureEngine
from core.services.global_intel.coordinator import GlobalMarketIntelligenceService

def test_fx_currency_conversion():
    # Arrange
    norm = CurrencyNormalizationEngine()
    
    # Act
    # 100 USD to INR (rate standard: 83.0 INR per 1 USD)
    val_inr = norm.convert_amount(100.0, "USD", "INR")
    # 8300 INR back to USD
    val_usd = norm.convert_amount(8300.0, "INR", "USD")
    
    # Assert
    assert val_inr == 8300.0
    assert val_usd == 100.0

def test_cross_asset_correlations():
    # Arrange
    series = {
        "A": [10.0, 10.5, 11.0, 10.8, 11.2],
        "B": [20.0, 21.0, 22.0, 21.6, 22.4] # High positive correlation (returns: 0.05, 0.047, -0.018, 0.037)
    }
    
    # Act
    corr = CrossAssetAnalyticsEngine.calculate_correlation_matrix(series)
    
    # Assert
    assert "A" in corr
    assert "B" in corr
    assert corr["A"]["B"] > 0.90 # Strong positive correlation return alignment

def test_sector_rotation_strength():
    # Arrange
    series = {
        "Tech": [100 + i for i in range(40)], # Rising
        "Utilities": [100 - i for i in range(40)] # Falling
    }
    
    # Act
    rot = CrossAssetAnalyticsEngine.calculate_sector_rotation(series)
    
    # Assert
    assert rot["Tech"] > 0.0
    assert rot["Utilities"] < 0.0

def test_alternative_data_intelligence():
    # Arrange
    sentiment_scores = [0.2, 0.5, -0.1, 0.4]
    
    # Act
    agg_sent = AlternativeDataManager.aggregate_news_sentiment(sentiment_scores)
    esg = AlternativeDataManager.calculate_esg_score_normalized(70.0, 80.0, 90.0)
    macro = AlternativeDataManager.extract_macro_signals(0.04, 0.02, 0.04) # High growth, low inflation = Expansion
    
    # Assert
    assert agg_sent == 0.25
    assert esg["total_esg_score"] == 80.0
    assert macro["macro_regime"] == "EXPANSION"

def test_market_microstructure_liquidity():
    # Arrange
    asks = [(100.5, 10), (100.6, 20)]
    bids = [(100.1, 15), (100.0, 30)]
    
    # Act
    spread = MarketMicrostructureEngine.calculate_spread_metrics(100.5, 100.1)
    depth = MarketMicrostructureEngine.evaluate_order_book_depth(asks, bids)
    vol_reg = MarketMicrostructureEngine.classify_volatility_regime([0.15] * 15 + [0.35]) # Last spike
    
    # Assert
    assert spread["spread_absolute"] == pytest.approx(0.4)
    assert depth["imbalance_ratio"] > 0.0 # Bid bias (15 bids vs 10 asks within 1%)
    assert vol_reg == "HIGH_VOLATILITY"

@pytest.mark.asyncio
async def test_compile_global_snapshot_database():
    # Arrange
    db = AsyncMock(spec=AsyncSession)
    
    session_statuses = {"NSE": "OPEN"}
    prices_series = {"AAPL": [180.0, 185.0]}
    sector_indices = {"Tech": [120.0, 125.0]}
    sentiment_scores = [0.4]
    esg_profile = {"env": 80.0, "soc": 80.0, "gov": 80.0}
    macro_indicators = {"gdp": 0.02, "inflation": 0.03, "interest": 0.04}
    book_asks = {"AAPL": [(185.2, 10)]}
    book_bids = {"AAPL": [(185.0, 20)]}
    asset_weights = {"AAPL": 1.0}
    asset_regions = {"AAPL": "Americas"}
    assets_value = {"AAPL": 1000.0}
    assets_currency = {"AAPL": "USD"}
    historical_vols = [0.15] * 12
    
    # Act
    snap = await GlobalMarketIntelligenceService.compile_global_snapshot(
        db=db,
        session_statuses=session_statuses,
        prices_series=prices_series,
        sector_indices=sector_indices,
        sentiment_scores=sentiment_scores,
        esg_profile=esg_profile,
        macro_indicators=macro_indicators,
        book_asks=book_asks,
        book_bids=book_bids,
        asset_weights=asset_weights,
        asset_regions=asset_regions,
        assets_value=assets_value,
        assets_currency=assets_currency,
        historical_vols=historical_vols
    )
    
    # Assert
    assert snap.data_quality_score == 0.98
    assert snap.session_status["NSE"] == "OPEN"
    db.add.assert_called()

from core.routers.global_intelligence_router import get_latest_market_snapshot

@pytest.mark.asyncio
async def test_get_latest_market_snapshot():
    # Arrange
    db = AsyncMock(spec=AsyncSession)
    
    # Mocking select(GlobalMarketSnapshot)
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = None  # Mock no existing snapshot to trigger auto-seed
    db.execute.return_value = mock_result
    
    # Act
    res = await get_latest_market_snapshot(db)
    
    # Assert
    assert res is not None
    assert "snapshot_id" in res
    assert res["session_status"]["NSE"] == "OPEN"
    db.commit.assert_called()

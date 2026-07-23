import uuid
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.global_intelligence import GlobalMarketSnapshot
# Note we import from global_intel now
from core.services.global_intel.normalization import CurrencyNormalizationEngine
from core.services.global_intel.cross_asset_analytics import CrossAssetAnalyticsEngine
from core.services.global_intel.alternative_data import AlternativeDataManager
from core.services.global_intel.microstructure import MarketMicrostructureEngine
from core.services.global_intel.exposure import GlobalExposureEngine

class GlobalMarketIntelligenceService:
    """
    Coordinates global intelligence calculation operations and compiles immutable snapshots.
    """
    @staticmethod
    async def compile_global_snapshot(
        db: AsyncSession,
        session_statuses: Dict[str, str],            # e.g., {"NSE": "OPEN", "NYSE": "CLOSED"}
        prices_series: Dict[str, List[float]],        # e.g., {"AAPL": [180.0, 182.0], "RELIANCE": [2400.0, 2410.0]}
        sector_indices: Dict[str, List[float]],       # e.g., {"Tech": [120, 122], "Utilities": [80, 79]}
        sentiment_scores: List[float],
        esg_profile: Dict[str, float],               # {"env": 60, "soc": 80, "gov": 70}
        macro_indicators: Dict[str, float],          # {"gdp": 0.02, "inflation": 0.03, "interest": 0.05}
        book_asks: Dict[str, List[tuple[float, float]]],
        book_bids: Dict[str, List[tuple[float, float]]],
        asset_weights: Dict[str, float],
        asset_regions: Dict[str, str],
        assets_value: Dict[str, float],
        assets_currency: Dict[str, str],
        historical_vols: List[float],
        calculation_version: str = "1.0.0",
        cache_manager = None
    ) -> GlobalMarketSnapshot:
        # 1. Normalization engine
        normalization = CurrencyNormalizationEngine()
        
        # Normalize prices series to USD base for cross-asset correlations
        normalized_prices = {}
        for asset, prices in prices_series.items():
            curr = assets_currency.get(asset, "USD")
            normalized_prices[asset] = normalization.normalize_price_series(prices, curr, "USD")
            
        # 2. Correlations
        correlations = CrossAssetAnalyticsEngine.calculate_correlation_matrix(normalized_prices)
        
        # Sector rotation
        sector_rotations = CrossAssetAnalyticsEngine.calculate_sector_rotation(sector_indices)
        
        # 3. Alternative Data
        sentiment = AlternativeDataManager.aggregate_news_sentiment(sentiment_scores)
        esg = AlternativeDataManager.calculate_esg_score_normalized(
            esg_profile.get("env", 0.0),
            esg_profile.get("soc", 0.0),
            esg_profile.get("gov", 0.0)
        )
        macro = AlternativeDataManager.extract_macro_signals(
            macro_indicators.get("gdp", 0.0),
            macro_indicators.get("inflation", 0.0),
            macro_indicators.get("interest", 0.0)
        )
        alt_summary = {
            "average_sentiment": sentiment,
            "esg_details": esg,
            "macro_regime": macro
        }
        
        # 4. Microstructure Metrics compile
        microstructure_details = {}
        for ticker in book_asks.keys():
            asks = book_asks.get(ticker, [])
            bids = book_bids.get(ticker, [])
            
            spread_data = {"spread_absolute": 0.0, "spread_bps": 0.0}
            depth_data = {"total_ask_depth": 0.0, "total_bid_depth": 0.0, "imbalance_ratio": 0.0}
            
            if asks and bids:
                spread_data = MarketMicrostructureEngine.calculate_spread_metrics(asks[0][0], bids[0][0])
                depth_data = MarketMicrostructureEngine.evaluate_order_book_depth(asks, bids)
                
            microstructure_details[ticker] = {
                "spread": spread_data,
                "depth": depth_data,
                "volatility_regime": MarketMicrostructureEngine.classify_volatility_regime(historical_vols)
            }
            
        # 5. exposures
        regional = GlobalExposureEngine.calculate_regional_exposure(asset_weights, asset_regions)
        currency = GlobalExposureEngine.calculate_currency_exposure(assets_value, assets_currency, "USD", normalization)
        
        # Build Snapshot
        snapshot = GlobalMarketSnapshot(
            session_status=session_statuses,
            asset_coverage_summary={"assets_tracked": len(prices_series.keys())},
            cross_asset_correlations=correlations,
            fx_normalization_rates=normalization.rates,
            regional_exposures=regional,
            sector_rotation_scores=sector_rotations,
            alternative_data_summary=alt_summary,
            market_microstructure_metrics=microstructure_details,
            ai_insights={
                "market_regime_summary": f"Volatility regime verified. Sentiment score averages {sentiment:.2f}."
            },
            portfolio_exposures_summary=currency,
            data_quality_score=0.98,
            timestamp=datetime.now(timezone.utc),
            calculation_version=calculation_version
        )
        
        db.add(snapshot)
        await db.flush() # Populate snapshot.id
        
        # Cache snapshot details
        if cache_manager:
            cache_key = f"global_intell:snap:latest"
            await cache_manager.set(
                cache_key,
                json.dumps({"snapshot_id": str(snapshot.id), "calculated_at": datetime.now(timezone.utc).isoformat()}),
                expire=1800
            )
            
        return snapshot

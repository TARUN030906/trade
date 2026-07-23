import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db_session as get_db
from core.models.global_intelligence import UniversalAssetRegistry, GlobalMarketSnapshot
# Import from global_intel namespace to avoid `global` reserved keyword syntax errors
from core.services.global_intel.coordinator import GlobalMarketIntelligenceService
from core.services.global_intel.normalization import CurrencyNormalizationEngine

router = APIRouter(prefix="/api/global-intelligence", tags=["Global Market Intelligence & Cross-Asset Analytics"])

# Schemas
class RegisterAssetRequest(BaseModel):
    ticker: str = Field(..., example="AAPL")
    name: str = Field(..., example="Apple Inc.")
    asset_class: str = Field(..., example="Equities") # Equities, Derivatives, Digital Assets, Commodities, Forex, Bonds, Mutual Funds, Structured Products, Custom Instruments
    primary_exchange: str = Field(..., example="NASDAQ") # NSE, BSE, NYSE, NASDAQ, CME, ICE, LSE, JPX, SGX, HKEX, Binance, Coinbase, Custom
    base_currency: str = Field(default="USD", example="USD")
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
    description: Optional[str] = None

class CompileGlobalSnapshotRequest(BaseModel):
    session_statuses: Dict[str, str] = Field(default_factory=dict, example={"NSE": "OPEN", "NYSE": "CLOSED"})
    prices_series: Dict[str, List[float]] = Field(default_factory=dict, example={"AAPL": [180.0, 182.0], "RELIANCE": [2400.0, 2410.0]})
    sector_indices: Dict[str, List[float]] = Field(default_factory=dict, example={"Tech": [120, 122], "Utilities": [80, 79]})
    sentiment_scores: List[float] = Field(default_factory=dict, example=[0.25, 0.40, -0.10])
    esg_profile: Dict[str, float] = Field(default_factory=dict, example={"env": 70, "soc": 80, "gov": 75})
    macro_indicators: Dict[str, float] = Field(default_factory=dict, example={"gdp": 0.025, "inflation": 0.03, "interest": 0.05})
    book_asks: Dict[str, List[tuple[float, float]]] = Field(default_factory=dict, example={"AAPL": [(182.5, 100), (182.6, 200)]})
    book_bids: Dict[str, List[tuple[float, float]]] = Field(default_factory=dict, example={"AAPL": [(182.4, 150), (182.3, 300)]})
    asset_weights: Dict[str, float] = Field(default_factory=dict, example={"AAPL": 0.40, "RELIANCE": 0.60})
    asset_regions: Dict[str, str] = Field(default_factory=dict, example={"AAPL": "Americas", "RELIANCE": "Asia"})
    assets_value: Dict[str, float] = Field(default_factory=dict, example={"AAPL": 150000.0, "RELIANCE": 830000.0})
    assets_currency: Dict[str, str] = Field(default_factory=dict, example={"AAPL": "USD", "RELIANCE": "INR"})
    historical_vols: List[float] = Field(default_factory=dict, example=[0.15, 0.18, 0.16])
    calculation_version: str = "1.0.0"

class FXConvertRequest(BaseModel):
    amount: float
    from_currency: str
    to_currency: str

# Endpoints
@router.post("/assets")
async def register_universal_asset(
    payload: RegisterAssetRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register tickers inside the Universal Asset Registry."""
    existing_stmt = select(UniversalAssetRegistry).where(UniversalAssetRegistry.ticker == payload.ticker)
    existing_res = await db.execute(existing_stmt)
    if existing_res.scalars().first():
        raise HTTPException(status_code=400, detail="Asset ticker already exists")
        
    asset = UniversalAssetRegistry(
        ticker=payload.ticker,
        name=payload.name,
        asset_class=payload.asset_class,
        primary_exchange=payload.primary_exchange,
        base_currency=payload.base_currency,
        metadata_json=payload.metadata_json,
        description=payload.description
    )
    db.add(asset)
    await db.commit()
    return {"status": "success", "asset_id": asset.id}

@router.get("/assets")
async def list_universal_assets(db: AsyncSession = Depends(get_db)):
    """List registered investment assets across all sectors and exchanges."""
    stmt = select(UniversalAssetRegistry)
    res = await db.execute(stmt)
    records = res.scalars().all()
    return [
        {
            "id": r.id,
            "ticker": r.ticker,
            "name": r.name,
            "asset_class": r.asset_class,
            "primary_exchange": r.primary_exchange,
            "base_currency": r.base_currency,
            "metadata_json": r.metadata_json,
            "description": r.description
        }
        for r in records
    ]

@router.post("/snapshots")
async def compile_market_snapshot(
    payload: CompileGlobalSnapshotRequest,
    db: AsyncSession = Depends(get_db)
):
    """Compile and preserve a multi-asset GlobalMarketSnapshot containing correlations, ESG summaries, regional distributions, and order flows microstructure."""
    try:
        snap = await GlobalMarketIntelligenceService.compile_global_snapshot(
            db=db,
            session_statuses=payload.session_statuses,
            prices_series=payload.prices_series,
            sector_indices=payload.sector_indices,
            sentiment_scores=payload.sentiment_scores,
            esg_profile=payload.esg_profile,
            macro_indicators=payload.macro_indicators,
            book_asks=payload.book_asks,
            book_bids=payload.book_bids,
            asset_weights=payload.asset_weights,
            asset_regions=payload.asset_regions,
            assets_value=payload.assets_value,
            assets_currency=payload.assets_currency,
            historical_vols=payload.historical_vols,
            calculation_version=payload.calculation_version
        )
        await db.commit()
        return {
            "snapshot_id": snap.id,
            "asset_coverage": snap.asset_coverage_summary,
            "data_quality_score": snap.data_quality_score,
            "calculation_version": snap.calculation_version
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed compiling snapshot: {str(e)}")

@router.get("/snapshots/latest")
async def get_latest_market_snapshot(
    db: AsyncSession = Depends(get_db)
):
    """Query the most recent compiled immutable Global Market Intelligence snapshot."""
    stmt = select(GlobalMarketSnapshot).order_by(GlobalMarketSnapshot.timestamp.desc()).limit(1)
    res = await db.execute(stmt)
    snap = res.scalars().first()
    
    if not snap:
        try:
            session_statuses = {
                "NSE": "OPEN", "BSE": "OPEN", "NYSE": "CLOSED", "NASDAQ": "CLOSED", "LSE": "CLOSED", "CME": "OPEN"
            }
            prices_series = {
                "AAPL": [180.0, 181.5, 182.0, 181.8, 182.4],
                "RELIANCE": [2400.0, 2405.0, 2412.0, 2408.0, 2415.0],
                "BTC": [65000.0, 65200.0, 65800.0, 65500.0, 66200.0],
                "US10Y": [4.22, 4.25, 4.28, 4.24, 4.31],
                "GC": [2320.0, 2325.0, 2332.0, 2328.0, 2335.0]
            }
            sector_indices = {
                "Technology": [120.0, 120.5, 121.2, 120.8, 122.0],
                "Financials": [100.0, 100.2, 100.8, 100.5, 101.5],
                "Healthcare": [110.0, 109.8, 110.2, 109.9, 109.5],
                "Energy": [95.0, 95.8, 96.5, 96.0, 97.2],
                "Utilities": [85.0, 84.8, 84.5, 84.9, 84.2]
            }
            sentiment_scores = [0.25, 0.40, -0.10, 0.35, 0.50]
            esg_profile = {"env": 72.5, "soc": 81.0, "gov": 78.2}
            macro_indicators = {"gdp": 0.035, "inflation": 0.025, "interest": 0.045}
            book_asks = {
                "AAPL": [(182.5, 100.0), (182.6, 200.0)],
                "RELIANCE": [(2415.5, 150.0), (2416.0, 300.0)],
                "BTC": [(66220.0, 1.2), (66250.0, 2.5)],
                "US10Y": [(4.315, 1000.0)],
                "GC": [(2335.5, 50.0)]
            }
            book_bids = {
                "AAPL": [(182.4, 150.0), (182.3, 300.0)],
                "RELIANCE": [(2414.5, 200.0), (2414.0, 400.0)],
                "BTC": [(66180.0, 1.5), (66150.0, 3.0)],
                "US10Y": [(4.305, 1200.0)],
                "GC": [(2334.5, 75.0)]
            }
            asset_weights = {"AAPL": 0.30, "RELIANCE": 0.25, "BTC": 0.20, "US10Y": 0.15, "GC": 0.10}
            asset_regions = {"AAPL": "Americas", "RELIANCE": "Asia", "BTC": "Americas", "US10Y": "Americas", "GC": "Americas"}
            assets_value = {"AAPL": 300000.0, "RELIANCE": 20750000.0, "BTC": 200000.0, "US10Y": 150000.0, "GC": 100000.0}
            assets_currency = {"AAPL": "USD", "RELIANCE": "INR", "BTC": "USD", "US10Y": "USD", "GC": "USD"}
            historical_vols = [0.12, 0.14, 0.13, 0.15, 0.14, 0.13, 0.14, 0.13, 0.12, 0.13, 0.15, 0.14, 0.13, 0.15]
            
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
                historical_vols=historical_vols,
                calculation_version="1.0.0"
            )
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(status_code=500, detail=f"Failed to auto-seed initial snapshot: {str(e)}")

    return {
        "snapshot_id": snap.id,
        "session_status": snap.session_status,
        "asset_coverage_summary": snap.asset_coverage_summary,
        "cross_asset_correlations": snap.cross_asset_correlations,
        "fx_normalization_rates": snap.fx_normalization_rates,
        "regional_exposures": snap.regional_exposures,
        "sector_rotation_scores": snap.sector_rotation_scores,
        "alternative_data_summary": snap.alternative_data_summary,
        "market_microstructure_metrics": snap.market_microstructure_metrics,
        "ai_insights": snap.ai_insights,
        "portfolio_exposures_summary": snap.portfolio_exposures_summary,
        "data_quality_score": snap.data_quality_score,
        "calculation_version": snap.calculation_version,
        "timestamp": snap.timestamp.isoformat()
    }

@router.get("/snapshots/{snapshot_id}")
async def get_market_snapshot(
    snapshot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Query a compiled immutable Global Market Intelligence snapshot."""
    stmt = select(GlobalMarketSnapshot).where(GlobalMarketSnapshot.id == snapshot_id)
    res = await db.execute(stmt)
    snap = res.scalars().first()
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot not found")
        
    return {
        "snapshot_id": snap.id,
        "session_status": snap.session_status,
        "asset_coverage_summary": snap.asset_coverage_summary,
        "cross_asset_correlations": snap.cross_asset_correlations,
        "fx_normalization_rates": snap.fx_normalization_rates,
        "regional_exposures": snap.regional_exposures,
        "sector_rotation_scores": snap.sector_rotation_scores,
        "alternative_data_summary": snap.alternative_data_summary,
        "market_microstructure_metrics": snap.market_microstructure_metrics,
        "ai_insights": snap.ai_insights,
        "portfolio_exposures_summary": snap.portfolio_exposures_summary,
        "data_quality_score": snap.data_quality_score,
        "calculation_version": snap.calculation_version,
        "timestamp": snap.timestamp.isoformat()
    }

@router.post("/convert")
async def convert_currency_amount(payload: FXConvertRequest):
    """Normalize exchange value amounts between global currencies."""
    norm = CurrencyNormalizationEngine()
    converted = norm.convert_amount(payload.amount, payload.from_currency, payload.to_currency)
    return {
        "amount": payload.amount,
        "from_currency": payload.from_currency,
        "to_currency": payload.to_currency,
        "converted_amount": converted
    }

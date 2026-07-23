import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.models.analytics import PerformanceAnalyticsSnapshot, PortfolioAttributionLog, CustomBenchmarkRecord
from core.services.analytics.coordinator import PortfolioAnalyticsService

router = APIRouter(prefix="/api/analytics", tags=["Performance & Attribution Analytics"])

# Schemas
class BlendIndexWeight(BaseModel):
    ticker: str
    weight: float

class CreateBenchmarkRequest(BaseModel):
    benchmark_name: str = Field(..., example="Blended Growth Bench")
    index_ticker: str = Field(..., example="BLENDED")
    is_blended: bool = Field(default=False)
    blend_weights: Dict[str, float] = Field(default_factory=dict, example={"^NSEI": 0.60, "^BSESN": 0.40})
    description: Optional[str] = None

class CompileSnapshotRequest(BaseModel):
    portfolio_id: uuid.UUID
    benchmark_id: Optional[uuid.UUID] = None
    returns: List[float]
    benchmark_returns: List[float]
    factors: Dict[str, List[float]] = Field(default_factory=dict)
    trades: List[Dict[str, Any]] = Field(default_factory=list)
    fills: List[Dict[str, Any]] = Field(default_factory=list)
    portfolio_weights: Dict[str, float] = Field(default_factory=dict)
    benchmark_weights: Dict[str, float] = Field(default_factory=dict)
    portfolio_sector_returns: Dict[str, float] = Field(default_factory=dict)
    benchmark_sector_returns: Dict[str, float] = Field(default_factory=dict)
    analysis_period: str = "daily"
    risk_free_rate_daily: float = 0.0

class MultiPortfolioAggregationRequest(BaseModel):
    portfolios_returns: List[List[float]]
    weights: List[float]

# Endpoints
@router.post("/benchmarks")
async def create_benchmark(
    payload: CreateBenchmarkRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register custom or blended benchmark targets."""
    # Check if duplicate name
    existing_stmt = select(CustomBenchmarkRecord).where(CustomBenchmarkRecord.benchmark_name == payload.benchmark_name)
    existing_res = await db.execute(existing_stmt)
    if existing_res.scalars().first():
        raise HTTPException(status_code=400, detail="Benchmark name already exists")
        
    bench = CustomBenchmarkRecord(
        benchmark_name=payload.benchmark_name,
        index_ticker=payload.index_ticker,
        is_blended=payload.is_blended,
        blend_weights=payload.blend_weights,
        description=payload.description
    )
    db.add(bench)
    await db.commit()
    return {"status": "success", "benchmark_id": bench.id}

@router.get("/benchmarks")
async def list_benchmarks(db: AsyncSession = Depends(get_db)):
    """List all registered performance indexes."""
    stmt = select(CustomBenchmarkRecord)
    res = await db.execute(stmt)
    records = res.scalars().all()
    return [
        {
            "id": r.id,
            "benchmark_name": r.benchmark_name,
            "index_ticker": r.index_ticker,
            "is_blended": r.is_blended,
            "blend_weights": r.blend_weights,
            "description": r.description
        }
        for r in records
    ]

@router.post("/snapshots")
async def compile_analytics_snapshot(
    payload: CompileSnapshotRequest,
    db: AsyncSession = Depends(get_db)
):
    """Calculate and save immutable performance, attribution, risk and factor snapshot logs."""
    try:
        snap, attrib = await PortfolioAnalyticsService.compile_execution_snapshot(
            db=db,
            portfolio_id=payload.portfolio_id,
            benchmark_id=payload.benchmark_id,
            returns=payload.returns,
            benchmark_returns=payload.benchmark_returns,
            factors=payload.factors,
            trades=payload.trades,
            fills=payload.fills,
            portfolio_weights=payload.portfolio_weights,
            benchmark_weights=payload.benchmark_weights,
            portfolio_sector_returns=payload.portfolio_sector_returns,
            benchmark_sector_returns=payload.benchmark_sector_returns,
            analysis_period=payload.analysis_period,
            risk_free_rate_daily=payload.risk_free_rate_daily
        )
        await db.commit()
        return {
            "snapshot_id": snap.id,
            "total_return": snap.total_return,
            "sharpe_ratio": snap.sharpe_ratio,
            "max_drawdown": snap.maximum_drawdown,
            "confidence_status": snap.confidence_status
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed compiling analytics: {str(e)}")

@router.get("/snapshots/{snapshot_id}")
async def get_snapshot_details(
    snapshot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve details for a computed Performance Analytics Snapshot."""
    stmt = select(PerformanceAnalyticsSnapshot).where(PerformanceAnalyticsSnapshot.id == snapshot_id)
    res = await db.execute(stmt)
    snap = res.scalars().first()
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot not found")
        
    # Get associated sector attributions
    attr_stmt = select(PortfolioAttributionLog).where(PortfolioAttributionLog.snapshot_id == snapshot_id)
    attr_res = await db.execute(attr_stmt)
    attrib_records = attr_res.scalars().all()
    
    return {
        "snapshot_id": snap.id,
        "portfolio_id": snap.portfolio_id,
        "benchmark_id": snap.benchmark_id,
        "analysis_period": snap.analysis_period,
        "total_return": snap.total_return,
        "annualized_return": snap.annualized_return,
        "alpha": snap.alpha,
        "beta": snap.beta,
        "sharpe_ratio": snap.sharpe_ratio,
        "sortino_ratio": snap.sortino_ratio,
        "maximum_drawdown": snap.maximum_drawdown,
        "attribution_summary": snap.attribution_summary,
        "factor_exposure_summary": snap.factor_exposure_summary,
        "execution_quality_summary": snap.execution_quality_summary,
        "benchmark_comparison": snap.benchmark_comparison,
        "confidence_status": snap.confidence_status,
        "calculation_version": snap.calculation_version,
        "timestamp": snap.timestamp.isoformat(),
        "sector_attributions": [
            {
                "sector_name": a.sector_name,
                "portfolio_weight": a.portfolio_weight,
                "benchmark_weight": a.benchmark_weight,
                "portfolio_return": a.portfolio_return,
                "benchmark_return": a.benchmark_return,
                "allocation_effect": a.allocation_effect,
                "selection_effect": a.selection_effect,
                "interaction_effect": a.interaction_effect,
                "total_effect": a.total_attribution_effect
            }
            for a in attrib_records
        ]
    }

@router.post("/aggregate")
async def aggregate_multi_portfolios(
    payload: MultiPortfolioAggregationRequest
):
    """Consolidate multiple strategy portfolios returns based on capital sizes weights."""
    aggregated = PortfolioAnalyticsService.aggregate_multi_portfolios(
        payload.portfolios_returns,
        payload.weights
    )
    return {"aggregated_returns": aggregated}

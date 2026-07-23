import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, ConfigDict
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.models.risk import RiskPolicy, RiskAssessmentSnapshot
from core.services.risk_engine import RiskGovernanceEngine, ScenarioAnalysisEngine

router = APIRouter(prefix="/risk", tags=["Risk Management"])

# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class PolicyCreateRequest(BaseModel):
    name: str
    max_position_size: float
    max_daily_loss_pct: float
    max_portfolio_loss_pct: float
    max_drawdown_pct: float
    max_sector_exposure_pct: float
    max_leverage: float
    max_concurrent_positions: int

    model_config = ConfigDict(from_attributes=True)

class PolicyResponse(BaseModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    name: str
    max_position_size: float
    max_daily_loss_pct: float
    max_portfolio_loss_pct: float
    max_drawdown_pct: float
    max_sector_exposure_pct: float
    max_leverage: float
    max_concurrent_positions: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class PositionInput(BaseModel):
    symbol: str
    market_value: float
    is_long: bool = True
    margin_required: float = 0.0

class EvaluateRequest(BaseModel):
    portfolio_id: uuid.UUID
    workspace_id: uuid.UUID
    cash: float
    positions: List[PositionInput]
    portfolio_returns: List[float] = []
    symbol_returns: Dict[str, List[float]] = {}
    peak_value: float = 100000.0
    current_value: float = 100000.0

class StressTestRequest(BaseModel):
    positions: List[PositionInput]
    free_cash: float

# ---------------------------------------------------------------------------
# REST Routes
# ---------------------------------------------------------------------------

@router.post("/evaluate", status_code=status.HTTP_201_CREATED)
async def evaluate_risk(
    payload: EvaluateRequest,
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
    current_user: User = Depends(get_current_user)
):
    """
    Executes a real-time risk assessment on a portfolio structure and returns
    and saves the RiskAssessmentSnapshot.
    """
    try:
        engine = RiskGovernanceEngine(db, redis_client)
        
        # Format positions input to dictionary format expected by the engine
        positions_list = []
        for pos in payload.positions:
            positions_list.append({
                "symbol": pos.symbol,
                "market_value": pos.market_value,
                "is_long": pos.is_long,
                "margin_required": pos.margin_required
            })

        snapshot = await engine.evaluate_portfolio(
            portfolio_id=payload.portfolio_id,
            workspace_id=payload.workspace_id,
            positions=positions_list,
            cash=payload.cash,
            portfolio_returns=payload.portfolio_returns,
            symbol_returns=payload.symbol_returns,
            peak_value=payload.peak_value,
            current_value=payload.current_value
        )
        await db.commit()
        return snapshot
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Engine evaluation error: {str(e)}"
        )

@router.get("/assessments/latest", response_model=Optional[Dict[str, Any]])
async def get_latest_snapshot(
    portfolio_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Retrieves the most recent risk assessment. Checks DB first."""
    from sqlalchemy import desc
    res = await db.execute(
        select(RiskAssessmentSnapshot)
        .where(RiskAssessmentSnapshot.portfolio_id == portfolio_id)
        .order_by(desc(RiskAssessmentSnapshot.timestamp))
        .limit(1)
    )
    snap = res.scalars().first()
    if not snap:
        return None

    return {
        "id": str(snap.id),
        "portfolio_id": str(snap.portfolio_id),
        "workspace_id": str(snap.workspace_id),
        "timestamp": snap.timestamp.isoformat(),
        "gross_exposure": snap.gross_exposure,
        "net_exposure": snap.net_exposure,
        "sector_exposure": snap.sector_exposure,
        "asset_allocation": snap.asset_allocation,
        "var_metrics": snap.var_metrics,
        "diversification_score": snap.diversification_score,
        "policy_violations": snap.policy_violations,
        "scenario_analysis": snap.scenario_analysis,
        "overall_risk_score": snap.overall_risk_score,
        "confidence": snap.confidence,
        "mitigation_recommendations": snap.mitigation_recommendations
    }

@router.get("/assessments", response_model=List[Dict[str, Any]])
async def list_assessments(
    portfolio_id: uuid.UUID,
    limit: int = 20,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Lists historical snapshots for the specified portfolio."""
    from sqlalchemy import desc
    res = await db.execute(
        select(RiskAssessmentSnapshot)
        .where(RiskAssessmentSnapshot.portfolio_id == portfolio_id)
        .order_by(desc(RiskAssessmentSnapshot.timestamp))
        .limit(limit)
    )
    snaps = res.scalars().all()
    results = []
    for snap in snaps:
        results.append({
            "id": str(snap.id),
            "portfolio_id": str(snap.portfolio_id),
            "workspace_id": str(snap.workspace_id),
            "timestamp": snap.timestamp.isoformat(),
            "gross_exposure": snap.gross_exposure,
            "net_exposure": snap.net_exposure,
            "sector_exposure": snap.sector_exposure,
            "asset_allocation": snap.asset_allocation,
            "var_metrics": snap.var_metrics,
            "diversification_score": snap.diversification_score,
            "policy_violations": snap.policy_violations,
            "scenario_analysis": snap.scenario_analysis,
            "overall_risk_score": snap.overall_risk_score,
            "confidence": snap.confidence,
            "mitigation_recommendations": snap.mitigation_recommendations
        })
    return results

@router.post("/scenarios", response_model=Dict[str, Any])
async def run_scenario_simulation(
    payload: StressTestRequest,
    current_user: User = Depends(get_current_user)
):
    """Runs high-level macroeconomic shifts against current positions."""
    positions_list = []
    for pos in payload.positions:
        positions_list.append({
            "symbol": pos.symbol,
            "market_value": pos.market_value,
            "is_long": pos.is_long,
            "margin_required": pos.margin_required
        })

    results = ScenarioAnalysisEngine.run_scenarios(positions_list, payload.free_cash)
    return results

# ---------------------------------------------------------------------------
# CRUD Policies
# ---------------------------------------------------------------------------

@router.get("/policies/active", response_model=PolicyResponse)
async def get_active_policy(
    workspace_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
    current_user: User = Depends(get_current_user)
):
    """Fetches active policy limit rules."""
    engine = RiskGovernanceEngine(db, redis_client)
    policy = await engine.get_or_create_active_policy(workspace_id)
    return policy

@router.post("/policies", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(
    workspace_id: uuid.UUID,
    payload: PolicyCreateRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Saves a new risk limit policy and sets it active, pausing others."""
    # Deactivate other policies
    from sqlalchemy import update
    await db.execute(
        update(RiskPolicy)
        .where(RiskPolicy.workspace_id == workspace_id)
        .values(is_active=False)
    )

    new_policy = RiskPolicy(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        name=payload.name,
        max_position_size=payload.max_position_size,
        max_daily_loss_pct=payload.max_daily_loss_pct,
        max_portfolio_loss_pct=payload.max_portfolio_loss_pct,
        max_drawdown_pct=payload.max_drawdown_pct,
        max_sector_exposure_pct=payload.max_sector_exposure_pct,
        max_leverage=payload.max_leverage,
        max_concurrent_positions=payload.max_concurrent_positions,
        is_active=True
    )
    db.add(new_policy)
    await db.commit()
    await db.refresh(new_policy)
    return new_policy

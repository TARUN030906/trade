import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, ConfigDict
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.models.optimization import PortfolioConstraint, OptimizationProposal
from core.services.optimization_engine import (
    OptimizationEngine,
    PositionSizer,
    CapitalAllocationManager,
    RebalancingEngine,
    BenchmarkEngine
)

router = APIRouter(prefix="/optimization", tags=["Portfolio Optimization"])

# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class PositionInput(BaseModel):
    symbol: str
    market_value: float
    is_long: bool = True
    margin_required: float = 0.0

class ConstraintUpdateRequest(BaseModel):
    portfolio_id: uuid.UUID
    workspace_id: uuid.UUID
    min_weight: float
    max_weight: float
    sector_limits: Dict[str, float] = {}
    asset_class_limits: Dict[str, float] = {}
    leverage_limit: float = 1.0
    max_turnover: float = 1.0
    max_transaction_cost: float = 500.0

class ProposalGenerateRequest(BaseModel):
    portfolio_id: uuid.UUID
    workspace_id: uuid.UUID
    cash: float
    positions: List[PositionInput]
    portfolio_returns: List[float] = []
    symbol_returns: Dict[str, List[float]] = {}
    benchmark_returns: List[float] = []
    
    # Optimization configurations
    objective_function: str = "Maximum Sharpe Ratio" # Equal Weight, Risk Parity, Minimum Variance, Maximum Sharpe Ratio
    optimization_model: str = "MVO"
    
    # Optional constraints overrides
    min_weight: Optional[float] = None
    max_weight: Optional[float] = None
    sector_limits: Optional[Dict[str, float]] = None
    leverage_limit: Optional[float] = None
    max_turnover: Optional[float] = None
    
    # Sizing parameters
    win_rate: float = 0.55
    win_loss_ratio: float = 1.5

class TradeItem(BaseModel):
    symbol: str
    side: str
    qty: int
    target_weight: float
    current_weight: float
    estimated_value: float

class ProposalResponse(BaseModel):
    id: uuid.UUID
    portfolio_id: uuid.UUID
    workspace_id: uuid.UUID
    objective_function: str
    optimization_model: str
    constraints_applied: List[Dict[str, Any]]
    current_allocation: Dict[str, float]
    recommended_allocation: Dict[str, float]
    suggested_trades: List[Dict[str, Any]]
    expected_return: float
    expected_volatility: float
    sharpe_ratio: float
    diversification_score: float
    tracking_error: float
    confidence_score: float
    status: str
    created_at: datetime
    expires_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ConstraintResponse(BaseModel):
    id: uuid.UUID
    portfolio_id: uuid.UUID
    workspace_id: uuid.UUID
    min_weight: float
    max_weight: float
    sector_limits: Dict[str, float]
    asset_class_limits: Dict[str, float]
    leverage_limit: float
    max_turnover: float
    max_transaction_cost: float
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/constraints", response_model=ConstraintResponse)
async def get_constraints(
    portfolio_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Retrieves active portfolio optimization constraints."""
    res = await db.execute(
        select(PortfolioConstraint)
        .where(
            PortfolioConstraint.portfolio_id == portfolio_id,
            PortfolioConstraint.is_active == True
        )
    )
    constraint = res.scalars().first()
    if not constraint:
        # Create a default constraint structure if none exists
        constraint = PortfolioConstraint(
            id=uuid.uuid4(),
            portfolio_id=portfolio_id,
            workspace_id=uuid.uuid4(), # default workspace relation
            min_weight=0.0,
            max_weight=0.50,
            sector_limits={"Technology": 0.40, "Financial Services": 0.30},
            asset_class_limits={"Equity": 0.80, "Cash": 1.00},
            leverage_limit=1.2,
            max_turnover=0.30,
            max_transaction_cost=300.0,
            custom_rules={},
            is_active=True
        )
        db.add(constraint)
        await db.commit()
        await db.refresh(constraint)
    return constraint

@router.post("/constraints", response_model=ConstraintResponse, status_code=status.HTTP_201_CREATED)
async def update_constraints(
    payload: ConstraintUpdateRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Saves and deploys new constraint limits, deactivating existing ones."""
    await db.execute(
        update(PortfolioConstraint)
        .where(PortfolioConstraint.portfolio_id == payload.portfolio_id)
        .values(is_active=False)
    )

    new_constraint = PortfolioConstraint(
        id=uuid.uuid4(),
        portfolio_id=payload.portfolio_id,
        workspace_id=payload.workspace_id,
        min_weight=payload.min_weight,
        max_weight=payload.max_weight,
        sector_limits=payload.sector_limits,
        asset_class_limits=payload.asset_class_limits,
        leverage_limit=payload.leverage_limit,
        max_turnover=payload.max_turnover,
        max_transaction_cost=payload.max_transaction_cost,
        custom_rules={},
        is_active=True
    )
    db.add(new_constraint)
    await db.commit()
    await db.refresh(new_constraint)
    return new_constraint

@router.post("/proposals", response_model=ProposalResponse, status_code=status.HTTP_201_CREATED)
async def generate_proposal(
    payload: ProposalGenerateRequest,
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
    current_user: User = Depends(get_current_user)
):
    """
    Executes raw mathematical solver optimization return a recommended
    weight structure wrapped inside an OptimizationProposal check.
    """
    # Fetch active limits to apply
    res_db = await db.execute(
        select(PortfolioConstraint)
        .where(
            PortfolioConstraint.portfolio_id == payload.portfolio_id,
            PortfolioConstraint.is_active == True
        )
    )
    db_constraint = res_db.scalars().first()

    # Settings priority: Request Overrides > Active Database Limits > Defaults
    min_w = payload.min_weight if payload.min_weight is not None else (db_constraint.min_weight if db_constraint else 0.0)
    max_w = payload.max_weight if payload.max_weight is not None else (db_constraint.max_weight if db_constraint else 1.0)
    sec_lims = payload.sector_limits if payload.sector_limits is not None else (db_constraint.sector_limits if db_constraint else {})
    lev_lim = payload.leverage_limit if payload.leverage_limit is not None else (db_constraint.leverage_limit if db_constraint else 1.0)
    turn_lim = payload.max_turnover if payload.max_turnover is not None else (db_constraint.max_turnover if db_constraint else 1.0)

    # 1. Map current weights
    total_val = payload.cash + sum(pos.market_value for pos in payload.positions)
    current_allocation = {}
    asset_prices = {}
    
    # Base asset price calculation mocks
    for pos in payload.positions:
        w_curr = pos.market_value / total_val if total_val > 0 else 0.0
        current_allocation[pos.symbol] = w_curr
        asset_prices[pos.symbol] = pos.market_value / 100.0 if pos.market_value > 0 else 100.0 # simulated price

    # Make sure cash returns value is included
    current_allocation["Cash"] = payload.cash / total_val if total_val > 0 else 0.0

    # 2. Execute optimization
    opt_res = OptimizationEngine.optimize(
        model_name=payload.objective_function,
        symbol_returns_history=payload.symbol_returns,
        current_allocation=current_allocation,
        min_weight=min_w,
        max_weight=max_w,
        sector_limits=sec_lims,
        leverage_limit=lev_lim,
        max_turnover=turn_lim
    )

    targ_w = opt_res["weights"]
    
    # 3. Generate suggested trades through rebalancing engine
    trades = RebalancingEngine.generate_rebalance_orders(
        portfolio_value=total_val,
        current_weights=current_allocation,
        target_weights=targ_w,
        asset_prices=asset_prices
    )

    # 4. Sizing Kelly criterion checks
    kelly_f = PositionSizer.calculate_kelly_fraction(payload.win_rate, payload.win_loss_ratio)

    # 5. Tracking Error Calculation
    te = BenchmarkEngine.calculate_tracking_error(payload.portfolio_returns, payload.benchmark_returns)

    # Diversification Score
    div_score = 1.0
    if "vol_matrix" in opt_res:
        # Sum of correlations calculation wrapper
        mat = opt_res["vol_matrix"]
        if mat.shape[0] > 1:
            div_score = float(1.0 - abs(np.mean(mat - np.diag(np.diag(mat)))))

    constraints_applied = [
        {"rule": "min_weight", "value": min_w},
        {"rule": "max_weight", "value": max_w},
        {"rule": "leverage_limit", "value": lev_lim},
        {"rule": "max_turnover", "value": turn_lim},
        {"rule": "kelly_multiplier", "value": kelly_f}
    ]

    proposal = OptimizationProposal(
        id=uuid.uuid4(),
        portfolio_id=payload.portfolio_id,
        workspace_id=payload.workspace_id,
        objective_function=payload.objective_function,
        optimization_model=payload.optimization_model,
        constraints_applied=constraints_applied,
        current_allocation=current_allocation,
        recommended_allocation=targ_w,
        suggested_trades=trades,
        expected_return=opt_res["expected_return"],
        expected_volatility=opt_res["expected_volatility"],
        sharpe_ratio=opt_res["sharpe_ratio"],
        diversification_score=div_score,
        tracking_error=te,
        confidence_score=float(0.85 + 0.10 * kelly_f),
        status="pending",
        created_at=datetime.now(timezone.utc),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=2)
    )

    db.add(proposal)
    await db.commit()
    await db.refresh(proposal)

    # Broadcast optimization updates to workspace channel
    if redis_client:
        event = {
            "event": "optimization_complete",
            "proposal_id": str(proposal.id),
            "portfolio_id": str(proposal.portfolio_id),
            "workspace_id": str(proposal.workspace_id),
            "status": proposal.status,
            "sharpe_ratio": proposal.sharpe_ratio,
            "recommended_allocation": proposal.recommended_allocation
        }
        import json
        await redis_client.publish(f"optimization:channel:{payload.workspace_id}", json.dumps(event))

    return proposal

@router.get("/proposals/{id}", response_model=ProposalResponse)
async def get_proposal(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Retrieves standard details for a specific proposal."""
    res = await db.execute(
        select(OptimizationProposal).where(OptimizationProposal.id == id)
    )
    prop = res.scalars().first()
    if not prop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Optimization proposal not found."
        )
    return prop

@router.post("/proposals/{id}/approve", response_model=ProposalResponse)
async def approve_proposal(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
    current_user: User = Depends(get_current_user)
):
    """Approves and executes the recommended allocations, trigger rebalancing order flows."""
    res = await db.execute(
        select(OptimizationProposal).where(OptimizationProposal.id == id)
    )
    prop = res.scalars().first()
    if not prop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Optimization proposal not found."
        )

    if prop.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Proposal has already been resolved with status: {prop.status}."
        )

    prop.status = "approved"
    await db.commit()
    await db.refresh(prop)

    # Broadcast allocation proposal approval on event bus
    if redis_client:
        import json
        event = {
            "event": "allocation_proposal_approved",
            "proposal_id": str(prop.id),
            "portfolio_id": str(prop.portfolio_id),
            "workspace_id": str(prop.workspace_id),
            "recommended_allocation": prop.recommended_allocation,
            "trades": prop.suggested_trades
        }
        await redis_client.publish(f"rebalance:channel:{prop.workspace_id}", json.dumps(event))

    return prop

@router.post("/proposals/{id}/reject", response_model=ProposalResponse)
async def reject_proposal(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Flags optimization proposal as rejected."""
    res = await db.execute(
        select(OptimizationProposal).where(OptimizationProposal.id == id)
    )
    prop = res.scalars().first()
    if not prop:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Optimization proposal not found."
        )

    if prop.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Proposal has already been resolved."
        )

    prop.status = "rejected"
    await db.commit()
    await db.refresh(prop)
    return prop

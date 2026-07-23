import uuid
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.models.strategy_snapshot import StrategySnapshot

from core.services.strategy.models import (
    StrategyDefinition, 
    BacktestConfig, 
    BacktestResult, 
    OptimizationConfig, 
    OptimizationResult, 
    MonteCarloConfig, 
    MonteCarloResult, 
    TradeLog
)
from core.services.strategy.versioning import StrategyVersionManager
from core.services.strategy.backtest import BacktestEngine
from core.services.strategy.optimization import StrategyOptimizer
from core.services.strategy.monte_carlo import MonteCarloEngine

from core.services.strategy.validator import StrategyValidator
from core.services.strategy.executor import StrategyExecutor
from core.services.strategy.ai_generator import AIStrategyGenerator

router = APIRouter(prefix="/strategy", tags=["strategy"])

def _generate_mock_historical_data(symbol: str) -> pd.DataFrame:
    """
    Generates realistic synthetic OHLC data for backtesting runs when DB access is missing.
    """
    np.random.seed(42)
    dates = pd.date_range(start="2026-01-01", periods=100, freq="1h")
    
    # Random walk price generator
    close = 100.0 + np.random.normal(0.1, 1.0, len(dates)).cumsum()
    open_prices = close - np.random.normal(0, 0.5, len(dates))
    high = np.maximum(open_prices, close) + np.random.exponential(0.3, len(dates))
    low = np.minimum(open_prices, close) - np.random.exponential(0.3, len(dates))
    volume = np.random.poisson(1000, len(dates)).astype(float)
    
    df = pd.DataFrame({
        "timestamp": dates.strftime("%Y-%m-%d %H:%M:%S"),
        "open": open_prices,
        "high": high,
        "low": low,
        "close": close,
        "volume": volume
    })
    return df

@router.post("", response_model=StrategyDefinition)
def create_strategy(strategy: StrategyDefinition):
    """
    Saves a new strategy definition or creates a version update.
    """
    try:
        saved = StrategyVersionManager.save_strategy(strategy)
        return saved
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[StrategyDefinition])
def list_strategies():
    """
    Lists the latest revision of all configured strategies.
    """
    return StrategyVersionManager.list_all_strategies()

@router.get("/{strategy_id}", response_model=StrategyDefinition)
def get_strategy(strategy_id: str, version: Optional[str] = None):
    """
    Retrieves a strategy by id and optional version.
    """
    strat = StrategyVersionManager.get_strategy(strategy_id, version)
    if not strat:
        raise HTTPException(status_code=404, detail="Strategy not found.")
    return strat

@router.get("/{strategy_id}/history", response_model=List[StrategyDefinition])
def get_strategy_history(strategy_id: str):
    """
    Lists audit log of strategy revisions.
    """
    return StrategyVersionManager.list_history(strategy_id)

@router.get("/{strategy_id}/compare")
def compare_strategy_versions(strategy_id: str, version_a: str, version_b: str):
    """
    Compares two strategy versions parameter changes and rule configs.
    """
    comparison = StrategyVersionManager.compare_versions(strategy_id, version_a, version_b)
    if "error" in comparison:
        raise HTTPException(status_code=400, detail=comparison["error"])
    return comparison

@router.post("/validate")
def validate_strategy_endpoint(strategy: StrategyDefinition):
    """
    Validates a trading strategy for circular references, invalid parameters, and look-ahead bias.
    """
    is_valid, error = StrategyValidator.validate(strategy)
    return {"is_valid": is_valid, "error": error}

@router.post("/generate")
def generate_strategy_endpoint(payload: Dict[str, Any]):
    """
    Generate a full StrategyDefinition from a natural language description prompt.
    """
    prompt = payload.get("prompt", "")
    if not prompt:
        raise HTTPException(status_code=400, detail="Missing Natural Language prompt.")
    
    try:
        strategy_def = AIStrategyGenerator.parse_natural_language(prompt)
        return strategy_def
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/snapshot", response_model=Dict[str, Any])
async def create_strategy_snapshot_endpoint(
    strategy: StrategyDefinition,
    owner_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Creates an immutable StrategySnapshot record inside the PostgreSQL database for executions consistency.
    """
    is_valid, error = StrategyValidator.validate(strategy)
    validation_status = "VALID" if is_valid else "INVALID"
    errors = [error] if error else []
    
    try:
        # Check if already exists, else create new
        snapshot = StrategySnapshot(
            strategy_id=uuid.UUID(strategy.id) if len(strategy.id) == 36 else uuid.uuid4(),
            version=strategy.version,
            name=strategy.name,
            description=strategy.description,
            owner_id=owner_id,
            asset_types=strategy.instruments,
            entry_rules=strategy.entry_rules.dict(),
            exit_rules=strategy.exit_rules.dict(),
            risk_rules=strategy.risk_rules.dict(),
            position_sizing_rules=strategy.position_sizing.dict(),
            indicators_used=[ind.dict() for ind in strategy.indicators],
            parameters=strategy.parameters,
            validation_status=validation_status,
            validation_errors=errors,
            backtest_summary={},
            paper_trading_summary={},
            live_trading_compatibility=is_valid
        )
        
        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        
        # Publish event on Redis pubsub
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        import json
        pool = get_redis_pool()
        r = Redis(connection_pool=pool)
        await r.publish("strategy:events", json.dumps({
            "event": "STRATEGY_CREATED",
            "snapshot_id": str(snapshot.id),
            "name": strategy.name,
            "version": strategy.version
        }))
        await r.aclose()
        
        return {
            "status": "SUCCESS", 
            "snapshot_id": str(snapshot.id), 
            "validation_status": validation_status
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create immutable snapshot: {str(e)}")

@router.post("/execute")
async def execute_strategy_endpoint(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Execute a compiled strategy snapshot across target execution mode: BACKTEST, PAPER, or LIVE.
    """
    snapshot_id_str = payload.get("snapshot_id")
    mode = payload.get("mode", "BACKTEST")
    
    if not snapshot_id_str:
        raise HTTPException(status_code=400, detail="Missing required snapshot_id param.")
        
    try:
        snapshot_id = uuid.UUID(snapshot_id_str)
        result = await StrategyExecutor.execute_strategy(db, snapshot_id, mode)
        
        # Publish event
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        import json
        pool = get_redis_pool()
        r = Redis(connection_pool=pool)
        await r.publish("strategy:events", json.dumps({
            "event": "STRATEGY_EXECUTED",
            "snapshot_id": snapshot_id_str,
            "mode": mode,
            "status": result.get("status")
        }))
        await r.aclose()
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution dispatch failed: {str(e)}")

@router.websocket("/events")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket events publisher channel for real time strategy metrics.
    """
    await websocket.accept()
    try:
        while True:
            # Maintain connection alive, broadcast simple echo or status ticks
            data = await websocket.receive_text()
            await websocket.send_json({"event": "ack", "payload": data})
    except WebSocketDisconnect:
        pass

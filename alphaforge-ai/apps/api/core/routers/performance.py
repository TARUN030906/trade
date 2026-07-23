import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from database import get_db_session
from core.routers.oms import get_current_user_or_mock
from core.services.performance.manager import OptimizationManager

router = APIRouter(prefix="/performance", tags=["Platform Optimization & Performance Tuning"])

# Pydantic Schemas
class ExplainQueryRequest(BaseModel):
    query_string: str = Field(..., examples=["SELECT * FROM orders WHERE status = 'COMPLETED'"])

class LoadTestRequest(BaseModel):
    profile_type: str = Field(..., examples=["LOAD"]) # LOAD, STRESS, SPIKE, SOAK
    target_concurrency: int = Field(..., gt=0, le=100, examples=[20])
    duration_seconds: float = Field(..., gt=0.0, le=10.0, examples=[2.0])

@router.post("/tune")
async def trigger_performance_tune(
    environment: str = Query("testing", examples=["testing", "staging", "production"]),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Triggers manual garbage collection, executes synthetic latency benchmarks,
    evaluates capacity limits, and returns a new PerformanceSnapshot.
    """
    manager = OptimizationManager()
    try:
        tune_result = await manager.execute_system_tune(db, environment=environment)
        return tune_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Performance tune process crashed: {str(e)}")

@router.get("/snapshots", response_model=List[Dict[str, Any]])
async def list_performance_snapshots(
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Fetches history of immutable PerformanceSnapshots logs.
    """
    manager = OptimizationManager()
    try:
        return await manager.list_snapshots(db, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profiler")
async def get_profiler_active_threads(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Dumps active python thread frames for debugging lock contention.
    """
    manager = OptimizationManager()
    return {
        "status": manager.profiler.get_profiler_status(),
        "thread_dump": manager.profiler.capture_thread_dump()
    }

@router.get("/db-optimizer/connection-pool")
async def get_db_connection_pool_metrics(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Retrieves SQLAlchemy AsyncEngine connection pool statistics.
    """
    manager = OptimizationManager()
    return manager.db_optimizer.get_connection_pool_metrics()

@router.get("/db-optimizer/recommendations")
async def get_missing_indexes_recommendations(
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Investigates database foreign key locks for index DDL recommendations.
    """
    manager = OptimizationManager()
    recs = await manager.db_optimizer.get_index_recommendations(db)
    return {"recommendations": recs}

@router.post("/db-optimizer/explain")
async def explain_sql_query_plan(
    payload: ExplainQueryRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Runs EXPLAIN against raw SQL queries to profile index lookups.
    """
    manager = OptimizationManager()
    plan = await manager.db_optimizer.explain_query(db, payload.query_string)
    return {"query": payload.query_string, "explain_plan": plan}

@router.get("/cache/stats")
async def get_cache_performance_statistics(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Queries hit/miss records for L1 Memory/L2 Redis caches.
    """
    manager = OptimizationManager()
    return manager.cache_engine.get_stats()

@router.post("/load-test")
async def trigger_mock_load_testing_simulation(
    payload: LoadTestRequest,
    current_user = Depends(get_current_user_or_mock)
):
    """
    Launches simulated traffic profiles to evaluate system under latency spikes.
    """
    manager = OptimizationManager()
    
    # Mock task that simulates typical API response (e.g. 5-15ms DB query + serialize)
    async def mock_api_call() -> bool:
        import random
        # 95% success rate simulation
        if random.random() > 0.95:
            raise RuntimeError("Database timeout error")
        await asyncio_sleep(random.uniform(0.005, 0.015))
        return True

    results = await manager.load_manager.execute_traffic_profile(
        task_func=mock_api_call,
        profile_type=payload.profile_type,
        target_concurrency=payload.target_concurrency,
        duration_seconds=payload.duration_seconds
    )
    return results

@router.get("/capacity")
async def get_capacity_planning_scaling(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Foresees saturation time-to-limits and offers worker/replica scaling counts.
    """
    manager = OptimizationManager()
    
    # Generate mock history to forecast saturation limits
    import time
    mock_history = [
        {"timestamp": time.time() - 7200, "cpu_pct": 32.0, "memory_pct": 52.0},
        {"timestamp": time.time() - 3600, "cpu_pct": 48.0, "memory_pct": 58.0},
        {"timestamp": time.time(), "cpu_pct": 56.0, "memory_pct": 62.0}
    ]
    
    forecast = manager.capacity_engine.predict_bottleneck(mock_history)
    saturation = manager.capacity_engine.evaluate_saturation_index(
        cpu_pct=56.0,
        memory_pct=62.0,
        active_websockets=len(manager.ws_engine.active_connections)
    )
    scaling = manager.capacity_engine.suggest_optimal_scaling(
        current_replicas=3,
        saturation_score_pct=saturation["saturation_score_pct"]
    )
    
    return {
        "current_status": saturation,
        "forecast": forecast,
        "scaling_recommendations": scaling
    }

async def asyncio_sleep(seconds: float):
    import asyncio
    await asyncio.sleep(seconds)

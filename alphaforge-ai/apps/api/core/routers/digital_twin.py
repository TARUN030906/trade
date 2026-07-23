import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from core.database.session import get_db
from core.models.digital_twin import DigitalTwin, Scenario, SimulationSnapshot
from core.services.simulation.twin_manager import TwinSynchronizationManager
from core.services.simulation.simulation_engine import SimulationEngine
from core.services.simulation.monte_carlo import MonteCarloEngine
from core.services.simulation.stress_tests import StressTestingEngine
from core.services.simulation.optimization_engine import OptimizationEngine
from core.services.simulation.forecast_manager import ForecastManager
from core.services.simulation.decision_intelligence import DecisionIntelligenceEngine

router = APIRouter(prefix="/simulation", tags=["simulation-platform"])

# Pydantic schemas
class TwinCreateRequest(BaseModel):
    name: str
    twin_type: str
    description: Optional[str] = None

class TwinSyncRequest(BaseModel):
    live_data: Dict[str, Any]

class ScenarioCreateRequest(BaseModel):
    name: str
    scenario_type: str # "HISTORICAL", "FORWARD", "HYPOTHETICAL"
    description: Optional[str] = None
    variables: Dict[str, Any] = {}

class ReplayRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    steps: int = 10

class ForwardRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    steps: int = 30

class MonteCarloRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    iterations: int = 100
    days: int = 30

class StressTestRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    shock_type: str

class OptimizationRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    risk_tolerance: float = 0.5

class ForecastRunRequest(BaseModel):
    twin_id: str
    scenario_id: str
    horizon_days: int = 14

class DecisionRunRequest(BaseModel):
    snapshot_ids: List[str]


# 1. Digital Twin endpoints
@router.post("/twins")
async def create_twin(payload: TwinCreateRequest, db: AsyncSession = Depends(get_db)):
    try:
        twin = await TwinSynchronizationManager.get_or_create_twin(
            db=db,
            name=payload.name,
            twin_type=payload.twin_type,
            description=payload.description
        )
        return {"status": "success", "twin_id": str(twin.id), "twin_type": twin.twin_type, "version": twin.version}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/twins")
async def list_twins(db: AsyncSession = Depends(get_db)):
    stmt = select(DigitalTwin)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "twin_id": str(i.id),
        "name": i.name,
        "twin_type": i.twin_type,
        "description": i.description,
        "version": i.version,
        "state_data": i.state_data
    } for i in items]

@router.post("/twins/{twin_id}/sync")
async def sync_twin(twin_id: str, payload: TwinSyncRequest, db: AsyncSession = Depends(get_db)):
    try:
        twin = await TwinSynchronizationManager.sync_twin(
            db=db,
            twin_id=twin_id,
            live_production_data=payload.live_data
        )
        return {"status": "success", "twin_id": str(twin.id), "version": twin.version, "state_data": twin.state_data}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 2. Scenarios endpoints
@router.post("/scenarios")
async def create_scenario(payload: ScenarioCreateRequest, db: AsyncSession = Depends(get_db)):
    try:
        scenario = Scenario(
            name=payload.name,
            scenario_type=payload.scenario_type.upper(),
            description=payload.description,
            variables=payload.variables,
            version="1.0.0"
        )
        db.add(scenario)
        await db.commit()
        await db.refresh(scenario)
        return {"status": "success", "scenario_id": str(scenario.id), "version": scenario.version}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/scenarios")
async def list_scenarios(db: AsyncSession = Depends(get_db)):
    stmt = select(Scenario)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "scenario_id": str(i.id),
        "name": i.name,
        "scenario_type": i.scenario_type,
        "description": i.description,
        "variables": i.variables
    } for i in items]


# 3. Simulation runner endpoints
@router.post("/simulations/replay")
async def run_replay(payload: ReplayRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await SimulationEngine.run_historical_replay(
            db=db,
            twin=twin,
            scenario=scenario,
            replay_steps=payload.steps
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "risk_metrics": snapshot.risk_metrics}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/simulations/forward")
async def run_forward(payload: ForwardRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await SimulationEngine.run_forward_simulation(
            db=db,
            twin=twin,
            scenario=scenario,
            steps=payload.steps
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "risk_metrics": snapshot.risk_metrics}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/simulations/monte-carlo")
async def run_monte_carlo(payload: MonteCarloRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await MonteCarloEngine.run_simulation(
            db=db,
            twin=twin,
            scenario=scenario,
            iterations=payload.iterations,
            days=payload.days
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "risk_metrics": snapshot.risk_metrics}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/simulations/stress-test")
async def run_stress_test(payload: StressTestRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await StressTestingEngine.run_stress_test(
            db=db,
            twin=twin,
            scenario=scenario,
            shock_type=payload.shock_type
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "risk_metrics": snapshot.risk_metrics}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/optimizations")
async def run_optimization(payload: OptimizationRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await OptimizationEngine.optimize_portfolio(
            db=db,
            twin=twin,
            scenario=scenario,
            risk_tolerance=payload.risk_tolerance
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "recommendations": snapshot.decision_recommendations}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/forecasts")
async def run_forecast(payload: ForecastRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        t_uuid = uuid.UUID(payload.twin_id)
        s_uuid = uuid.UUID(payload.scenario_id)

        res_twin = await db.execute(select(DigitalTwin).where(DigitalTwin.id == t_uuid))
        twin = res_twin.scalar_one_or_none()
        if not twin:
            raise HTTPException(status_code=404, detail="Digital twin not found")

        res_scen = await db.execute(select(Scenario).where(Scenario.id == s_uuid))
        scenario = res_scen.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=404, detail="Scenario not found")

        snapshot = await ForecastManager.generate_forecast(
            db=db,
            twin=twin,
            scenario=scenario,
            horizon_days=payload.horizon_days
        )
        return {"status": "success", "snapshot_id": str(snapshot.id), "simulation_id": snapshot.simulation_id, "forecast_results": snapshot.forecast_results}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 4. Decision Intelligence Aggregator
@router.post("/decisions")
async def get_decisions(payload: DecisionRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        uuids = [uuid.UUID(sid) for sid in payload.snapshot_ids]
        stmt = select(SimulationSnapshot).where(SimulationSnapshot.id.in_(uuids))
        res = await db.execute(stmt)
        snapshots = res.scalars().all()
        
        recommendations = DecisionIntelligenceEngine.generate_recommendations(snapshots)
        return {"status": "success", "recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

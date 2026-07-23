import sys
import os
import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

# Adjust path to enable apps/api imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))
os.environ["TESTING"] = "true"

from apps.api.main import app
from core.database.session import get_db
from core.models.digital_twin import DigitalTwin, Scenario, SimulationSnapshot
from core.services.simulation.twin_manager import TwinSynchronizationManager
from core.services.simulation.simulation_engine import SimulationEngine
from core.services.simulation.monte_carlo import MonteCarloEngine
from core.services.simulation.stress_tests import StressTestingEngine
from core.services.simulation.optimization_engine import OptimizationEngine
from core.services.simulation.forecast_manager import ForecastManager
from core.services.simulation.decision_intelligence import DecisionIntelligenceEngine

# 1. Twin Sync Manager tests
@pytest.mark.asyncio
async def test_twin_synchronization():
    db = AsyncMock()
    mock_twin = MagicMock()
    mock_twin.version = "1.0.0"
    mock_twin.state_data = {"holdings": {"AAPL": 100}}
    
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_twin
    db.execute.return_value = mock_result
    
    synced = await TwinSynchronizationManager.sync_twin(db, str(uuid.uuid4()), {"holdings": {"AAPL": 120}})
    
    assert synced.version == "1.0.1"
    assert synced.state_data["holdings"]["AAPL"] == 120

# 2. Simulation engine tests
@pytest.mark.asyncio
async def test_engines_projections():
    db = AsyncMock()
    twin = DigitalTwin(id=uuid.uuid4(), name="T1", twin_type="PORTFOLIO", state_data={"holdings": {"AAPL": 10}})
    scenario = Scenario(id=uuid.uuid4(), name="S1", scenario_type="HISTORICAL", variables={"shock_factor": 0.01})
    
    snapshot = await SimulationEngine.run_historical_replay(db, twin, scenario, replay_steps=5)
    assert snapshot.simulation_type == "HISTORICAL_REPLAY"
    assert "history" in snapshot.forecast_results
    assert len(snapshot.forecast_results["history"]) == 5

# 3. Monte Carlo & Optimization unit tests
@pytest.mark.asyncio
async def test_monte_carlo_calculations():
    db = AsyncMock()
    twin = DigitalTwin(id=uuid.uuid4(), name="T2", twin_type="PORTFOLIO", state_data={"holdings": {"AAPL": 10}})
    scenario = Scenario(id=uuid.uuid4(), name="S2", scenario_type="FORWARD", variables={"drift": 0.05, "volatility": 0.15})
    
    snapshot = await MonteCarloEngine.run_simulation(db, twin, scenario, iterations=10, days=5)
    assert snapshot.simulation_type == "MONTE_CARLO"
    assert "paths" in snapshot.forecast_results
    assert snapshot.risk_metrics["value_at_risk_95"] >= 0.0

@pytest.mark.asyncio
async def test_optimization_weights():
    db = AsyncMock()
    twin = DigitalTwin(id=uuid.uuid4(), name="T3", twin_type="PORTFOLIO", state_data={"holdings": {"AAPL": 10, "MSFT": 5}})
    scenario = Scenario(id=uuid.uuid4(), name="S3", scenario_type="FORWARD", variables={})
    
    snapshot = await OptimizationEngine.optimize_portfolio(db, twin, scenario, risk_tolerance=0.4)
    assert "AAPL" in snapshot.forecast_results["optimal_allocations"]
    assert "MSFT" in snapshot.forecast_results["optimal_allocations"]
    
# 4. Action recommendations decisions
def test_decision_recommendations():
    snapshot = MagicMock()
    snapshot.confidence_score = 0.8
    snapshot.risk_metrics = {"percent_drawdown": -12.0}
    snapshot.decision_recommendations = {"optimal_allocation": {"AAPL": 0.7}}
    
    decision = DecisionIntelligenceEngine.generate_recommendations([snapshot])
    assert decision["recommendation_profile"] == "OPPORTUNISTIC_EXPANSION"
    assert decision["confidence_score"] == 0.8

# 5. REST endpoints validation
@pytest.fixture
def mock_db():
    db = AsyncMock()
    
    mock_twin = DigitalTwin(
        id=uuid.uuid4(),
        name="Test Equity Portfolio",
        twin_type="PORTFOLIO",
        state_data={"holdings": {"AAPL": 100}},
        version="1.0.0"
    )
    mock_scenario = Scenario(
        id=uuid.uuid4(),
        name="Rate Hike Scenario",
        scenario_type="FORWARD",
        variables={"interest_rate_change": 0.02}
    )
    
    class MockResult:
        def __init__(self, stmt):
            self.stmt_str = str(stmt)
            
        def scalars(self):
            m = MagicMock()
            m.all.return_value = [mock_twin]
            return m
            
        def scalar_one_or_none(self):
            if "digital_twins" in self.stmt_str:
                return mock_twin
            elif "scenarios" in self.stmt_str:
                return mock_scenario
            return None

    async def mock_execute(stmt, *args, **kwargs):
        return MockResult(stmt)

    db.execute.side_effect = mock_execute
    yield db

@pytest.fixture
def test_client(mock_db):
    app.dependency_overrides[get_db] = lambda: mock_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

def test_endpoints_responses(test_client):
    req_payload = {
        "name": "Integration Twin",
        "twin_type": "PORTFOLIO",
        "description": "Port twin metadata"
    }
    res = test_client.post("/simulation/twins", json=req_payload)
    assert res.status_code == 200
    assert res.json()["status"] == "success"

    res_list = test_client.get("/simulation/twins")
    assert res_list.status_code == 200

    scen_payload = {
        "name": "Inflation Scenario",
        "scenario_type": "FORWARD",
        "description": "Macro inflations",
        "variables": {"drift": 0.02}
    }
    res_scen = test_client.post("/simulation/scenarios", json=scen_payload)
    assert res_scen.status_code == 200

    # Trigger replay
    mock_twin_id = str(uuid.uuid4())
    mock_scen_id = str(uuid.uuid4())
    
    sim_payload = {
        "twin_id": mock_twin_id,
        "scenario_id": mock_scen_id,
        "steps": 5
    }
    res_replay = test_client.post("/simulation/simulations/replay", json=sim_payload)
    assert res_replay.status_code == 200
    assert res_replay.json()["status"] == "success"

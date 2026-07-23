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
from core.services.workflow_engine import (
    ConditionEvaluationEngine,
    RetryManager,
    HumanTaskManager,
    WorkflowSimulator,
    AutomationMetricsEngine,
    WorkflowRuntime
)

# 1. Condition Evaluation Engine unit tests
def test_condition_evaluation():
    payload = {"price": 105.0, "status": "APPROVED", "nested": {"val": 10}}
    
    c1 = {"field": "price", "operator": "gt", "value": 100.0}
    c2 = {"field": "status", "operator": "eq", "value": "APPROVED"}
    c3 = {"field": "nested.val", "operator": "lt", "value": 15.0}

    assert ConditionEvaluationEngine.evaluate_condition(c1, payload) is True
    assert ConditionEvaluationEngine.evaluate_condition(c2, payload) is True
    assert ConditionEvaluationEngine.evaluate_condition(c3, payload) is True

    assert ConditionEvaluationEngine.evaluate_all([c1, c2, c3], payload) is True
    
    c_fail = {"field": "price", "operator": "lt", "value": 90.0}
    assert ConditionEvaluationEngine.evaluate_condition(c_fail, payload) is False

# 2. Backoff, Scheduler, & Task Manager unit tests
def test_engine_managers():
    # Backoff delays
    assert RetryManager.calculate_backoff(0, 1.0) == 1.0
    assert RetryManager.calculate_backoff(1, 1.0) == 2.0
    assert RetryManager.calculate_backoff(2, 1.0) == 4.0
    assert RetryManager.should_retry(1, 3) is True
    assert RetryManager.should_retry(3, 3) is False

    # Human Task Builder
    h_task = HumanTaskManager.build_task("Verify compliance report", "CompliancePartner", {"sig": "string"})
    assert h_task["task_name"] == "Verify compliance report"
    assert h_task["assignee_role"] == "CompliancePartner"
    assert h_task["status"] == "UNASSIGNED"

# 3. Optimization and Simulation unit tests
def test_simulations_and_metrics():
    defn = {
        "steps": [
            {"name": "Fetch Prices", "action": "MARKET_DATA_TASKS", "estimated_duration_ms": 20.0},
            {"name": "ML Inference", "action": "AI_TASKS", "estimated_duration_ms": 150.0}
        ]
    }
    # Dry run simulation with fail rate 0
    sim = WorkflowSimulator.simulate_execution(defn, fail_rate=0.0, inject_bottleneck=False)
    assert sim["success"] is True
    assert sim["total_duration_ms"] == 170.0

    # Bottleneck delay injection
    sim_bot = WorkflowSimulator.simulate_execution(
        {"steps": [{"name": "API Call", "action": "CALL_EXTERNAL_API", "estimated_duration_ms": 10.0}]},
        fail_rate=0.0,
        inject_bottleneck=True
    )
    assert sim_bot["total_duration_ms"] == 50.0 # 10 * 5.0
    assert len(sim_bot["suggestions"]) > 0

    # Financial Savings calculator
    mock_snapshot = MagicMock()
    mock_snapshot.current_state = "COMPLETED"
    mock_snapshot.step_history = [{}, {}]
    mock_snapshot.execution_metrics = {"total_duration_ms": 120.0}
    
    analytics = AutomationMetricsEngine.calculate_metrics([mock_snapshot])
    assert analytics["success_rate"] == 100.0
    assert analytics["execution_count"] == 1
    # 2 steps * 15.0 USD = 30.00 USD
    assert analytics["estimated_savings_usd"] == 30.0

# 4. Router API endpoints test
@pytest.fixture
def mock_db():
    db = AsyncMock()
    # Mock return list
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_result.scalar_one_or_none.return_value = None
    db.execute.return_value = mock_result
    yield db

@pytest.fixture
def test_client(mock_db):
    app.dependency_overrides[get_db] = lambda: mock_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

def test_workflow_router_endpoints_exist(test_client):
    # Definition Creation endpoint
    defn_payload = {
        "name": "Quant Backtest Pipeline",
        "description": "Trigger backtesting and compile logs",
        "version": "1.0.0",
        "steps": [
            {"name": "Run Backtest script", "action": "RESEARCH_TASKS", "estimated_duration_ms": 40.0}
        ]
    }
    res_def = test_client.post("/workflow/definitions", json=defn_payload)
    assert res_def.status_code == 200
    assert res_def.json()["status"] == "success"

    # Promotions Deploy endpoint
    promote_payload = {
        "workflow_id": str(uuid.uuid4()), # Valid but will trigger mock ORM checks
        "version": "1.0.1",
        "environment": "STAGING"
    }
    # Should get 404 since it checks database definition lookup
    res_promo = test_client.post("/workflow/deployments", json=promote_payload)
    assert res_promo.status_code == 404

    # Dry-run Simulator endpoint
    sim_payload = {
        "definition": defn_payload,
        "fail_rate": 0.0,
        "inject_bottleneck": False
    }
    res_sim = test_client.post("/workflow/simulations", json=sim_payload)
    assert res_sim.status_code == 200
    assert res_sim.json()["status"] == "success"
    assert res_sim.json()["simulation"]["success"] is True

    # Health Analytics metrics endpoint
    res_metrics = test_client.get("/workflow/metrics")
    assert res_metrics.status_code == 200
    assert res_metrics.json()["status"] == "success"

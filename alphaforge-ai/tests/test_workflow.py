import os
os.environ["TESTING"] = "true"

import pytest
import uuid
import json
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.workflow import WorkflowExecutionSnapshot
from core.services.workflow_engine import (
    ConditionEvaluationEngine,
    EventTriggerManager,
    RetryManager,
    ApprovalWorkflowManager,
    WorkflowRuntime
)

mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "workflow_admin"
    display_name = "Automation Maestro"
    email = "orchestrator@alphaforge.ai"
    is_active = True
    is_deleted = False

class MockRedis:
    async def publish(self, channel, message):
        return 1
    async def set(self, key, value, ex=None):
        return True
    async def get(self, key):
        return None

@pytest.fixture
def client_fixture():
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    from core.dependencies.auth import get_current_active_user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# 1. Engine & Math Tests
# ---------------------------------------------------------------------------

def test_condition_evaluation():
    # 1. Greater than Check
    criteria_gt = {"field": "last_price", "operator": "gt", "value": 150.0}
    assert ConditionEvaluationEngine.evaluate_condition(criteria_gt, {"last_price": 155.0}) is True
    assert ConditionEvaluationEngine.evaluate_condition(criteria_gt, {"last_price": 145.0}) is False

    # 2. Less than Check
    criteria_lt = {"field": "margin_level", "operator": "lt", "value": 1.5}
    assert ConditionEvaluationEngine.evaluate_condition(criteria_lt, {"margin_level": 1.45}) is True
    assert ConditionEvaluationEngine.evaluate_condition(criteria_lt, {"margin_level": 1.55}) is False

    # 3. Equality Check
    criteria_eq = {"field": "status", "operator": "eq", "value": "COMPLETED"}
    assert ConditionEvaluationEngine.evaluate_condition(criteria_eq, {"status": "completed"}) is True
    assert ConditionEvaluationEngine.evaluate_condition(criteria_eq, {"status": "FAILED"}) is False

    # 4. Nested dict fields Check
    criteria_nested = {"field": "detail.indicator.macd", "operator": "gt", "value": 0.5}
    assert ConditionEvaluationEngine.evaluate_condition(criteria_nested, {"detail": {"indicator": {"macd": 0.65}}}) is True


def test_trigger_filtering():
    trigger_def = {
        "trigger_type": "MARKET_DATA",
        "conditions": [
            {"field": "last_price", "operator": "gt", "value": 100.0}
        ]
    }
    # Match type and conditions
    assert EventTriggerManager.matches_trigger(trigger_def, "MARKET_DATA", {"last_price": 105.0}) is True
    # Non-matching trigger type
    assert EventTriggerManager.matches_trigger(trigger_def, "ALERTS", {"last_price": 105.0}) is False
    # Non-matching conditions
    assert EventTriggerManager.matches_trigger(trigger_def, "MARKET_DATA", {"last_price": 95.0}) is False


def test_retry_backoffs():
    assert RetryManager.calculate_backoff(0, 1.0) == 1.0
    assert RetryManager.calculate_backoff(1, 1.0) == 2.0
    assert RetryManager.calculate_backoff(2, 1.0) == 4.0
    assert RetryManager.should_retry(2, 3) is True
    assert RetryManager.should_retry(3, 3) is False


@pytest.mark.asyncio
async def test_workflow_runtime_execution():
    definition = {
        "workflow_id": "wf_test_101",
        "steps": [
            {
                "name": "Audit Check",
                "action": "EXECUTE_RISK_CHECK"
            },
            {
                "name": "Slack Alert",
                "action": "SEND_NOTIFICATION",
                "payload": {"channel": "slack"},
                "conditions": [{"field": "risk_passed", "operator": "eq", "value": "True"}]
            }
        ],
        "variables": {"test_var": "init"}
    }

    # Execute
    res = await WorkflowRuntime.run_workflow(definition, {"risk_passed": True})
    assert res["current_state"] == "COMPLETED"
    assert len(res["step_history"]) == 2
    assert res["step_history"][0]["status"] == "COMPLETED"
    assert res["variables"]["risk_passed"] is True
    assert res["variables"]["channel"] == "slack"


# ---------------------------------------------------------------------------
# 2. REST Router API Integration Testing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_workflow_routes(client_fixture):
    mock_snapshot = WorkflowExecutionSnapshot(
        workflow_id="wf_risk_mitigate",
        version="1.0.0",
        execution_id="exec_test_909",
        trigger_type="MARKET_DATA",
        trigger_payload={"price": 155.0},
        current_state="COMPLETED",
        step_history=[],
        input_variables={},
        output_variables={},
        retry_count=0,
        approval_state={},
        failure_reason=None,
        execution_metrics={"total_duration_ms": 120.0},
        started_timestamp=datetime.now(timezone.utc),
        completed_timestamp=datetime.now(timezone.utc),
        correlation_id="corr-123",
        last_update_timestamp=datetime.now(timezone.utc)
    )

    async def mock_execute(query, *args, **kwargs):
        res = Mock()
        res.scalars.return_value.first.return_value = mock_snapshot
        res.scalars.return_value.all.return_value = [mock_snapshot]
        return res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. POST /define
    wf_payload = {
        "workflow_id": "wf_risk_mitigate",
        "name": "Volatility Mitigation Run",
        "trigger_type": "MARKET_DATA",
        "steps": [
            {"name": "Check Margins", "action": "EXECUTE_RISK_CHECK"}
        ]
    }
    resp_def = client_fixture.post("/workflow/define", json=wf_payload)
    assert resp_def.status_code == 201
    assert resp_def.json()["workflow_id"] == "wf_risk_mitigate"

    # 2. GET /executions
    resp_execs = client_fixture.get("/workflow/executions")
    assert resp_execs.status_code == 200
    assert len(resp_execs.json()) > 0

    # 3. POST /trigger
    trig_payload = {
        "event_type": "MARKET_DATA",
        "workflow_id": "wf_risk_mitigate",
        "payload": {"last_price": 105.0}
    }
    resp_trig = client_fixture.post("/workflow/trigger", json=trig_payload)
    assert resp_trig.status_code == 200
    assert resp_trig.json()["final_state"] == "COMPLETED"

    # 4. POST /approvals/{id}
    resp_appr = client_fixture.post("/workflow/approvals/exec_test_909?action=APPROVE")
    assert resp_appr.status_code == 200
    assert resp_appr.json()["approval_state"]["status"] == "APPROVED"

    # 5. POST /ai/suggest
    resp_ai = client_fixture.post("/workflow/ai/suggest", json={"prompt": "If price drops below 10, notify."})
    assert resp_ai.status_code == 200
    assert len(resp_ai.json()["steps"]) > 0

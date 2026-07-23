import sys
import os
import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from datetime import datetime, timezone

# Adjust path to enable apps/api imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))
os.environ["TESTING"] = "true"

from apps.api.main import app
from core.database.session import get_db
from core.models.aiops import (
    AIOpsIncident,
    AIOpsRemediationPolicy,
    AIOpsMaintenancePeriod,
    AIOpsOperationalIntelligenceSnapshot
)
from core.services.aiops.predictive_failure import PredictiveFailureEngine
from core.services.aiops.root_cause import RootCauseAnalysisEngine
from core.services.aiops.capacity_optimizer import CapacityOptimizationEngine

@pytest.fixture
def mock_db():
    db = AsyncMock()
    
    mock_incident = AIOpsIncident(
        id=uuid.uuid4(),
        service_id="POSTGRESQL",
        severity="CRITICAL",
        status="TRIGGERED",
        summary="Test DB Incident",
        alerts_log=[]
    )
    
    mock_policy = AIOpsRemediationPolicy(
        id=uuid.uuid4(),
        name="auto-reclaim_db_connections",
        action_type="RECLAIM_DB_CONNECTIONS",
        auto_execute=True,
        conditions={"error_rate": 0.05},
        approvals_required=False
    )
    
    mock_maintenance = AIOpsMaintenancePeriod(
        id=uuid.uuid4(),
        description="Software upgrade patch",
        target_service="POSTGRESQL",
        scheduled_time=datetime.now(timezone.utc),
        duration_minutes={"duration": 60},
        health_checks=[]
    )
    
    mock_snapshot = AIOpsOperationalIntelligenceSnapshot(
        id=uuid.uuid4(),
        incident_id=str(mock_incident.id),
        service_id="POSTGRESQL",
        infra_region="us-east-1",
        predicted_issue="DATABASE_CONNECTION_EXHAUSTION",
        root_cause_confidence=0.92,
        recommended_remediation={"action": "RECLAIM_DB_CONNECTIONS"},
        approval_status="BYPASSED",
        executed_action="RECLAIM_DB_CONNECTIONS",
        recovery_validation={"service_alive": True},
        policy_evaluation={"policy_breached": True}
    )

    class MockResult:
        def __init__(self, stmt):
            self.stmt_str = str(stmt)
            
        def scalars(self):
            m = MagicMock()
            m.all.return_value = [mock_incident] if "aiops_incidents" in self.stmt_str else [mock_policy] if "aiops_remediation_policies" in self.stmt_str else [mock_maintenance]
            return m
            
        def scalar_one_or_none(self):
            if "aiops_remediation_policies" in self.stmt_str:
                return mock_policy
            elif "aiops_operational_snapshots" in self.stmt_str or "aiops_operational_snapshots" in self.stmt_str:
                return mock_snapshot
            elif "aiops_incidents" in self.stmt_str:
                return mock_incident
            return None

    async def mock_execute(stmt, *args, **kwargs):
        return MockResult(stmt)

    db.execute.side_effect = mock_execute
    yield db

@pytest.fixture
def client(mock_db):
    app.dependency_overrides[get_db] = lambda: mock_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_predictive_failure_heuristics():
    # 1. Failure prediction
    metrics = {"error_rate": 0.08, "latency_ms": 650.0}
    res = PredictiveFailureEngine.predict_failure(metrics)
    assert res["failure_predicted"] is True
    assert res["failure_probability"] > 0.50

    # 2. Degradation checks
    deg_metrics = {"avg_latency_ms": 100.0, "p99_latency_ms": 400.0}
    res_deg = PredictiveFailureEngine.detect_degradation(deg_metrics)
    assert res_deg["degradation_detected"] is True

    # 3. Capacity Forecast
    cap_metrics = {"cpu_usage_pct": 80.0, "cpu_growth_rate_per_hour": 2.0}
    res_cap = PredictiveFailureEngine.forecast_capacity(cap_metrics)
    assert res_cap["forecasted_exhaustion_hours"] == 10.0
    assert res_cap["exhaustion_predicted_24h"] is True

def test_root_cause_analysis_signatures():
    alerts = [
        {"source": "POSTGRESQL", "message": "max database pool connection limit reached"}
    ]
    res = RootCauseAnalysisEngine.analyze_incident(alerts)
    assert res["detected_root_cause"] == "DATABASE_CONNECTION_EXHAUSTION"
    assert res["remediation_suggestion"] == "RECLAIM_DB_CONNECTIONS"
    assert res["confidence_score"] == 0.92

def test_capacity_optimization_suggests():
    metrics = {"cpu_usage_pct": 90.0, "memory_usage_pct": 88.0, "db_connection_count": 85}
    opt = CapacityOptimizationEngine.optimize_resources(metrics)
    assert opt["optimization_suggested"] is True
    actions = [a["resource"] for a in opt["actions"]]
    assert "CPU" in actions
    assert "MEMORY" in actions
    assert "DATABASE_CONNECTIONS" in actions

def test_aiops_telemetry_endpoint(client):
    payload = {
        "service_id": "POSTGRESQL",
        "metrics": {"cpu_usage_pct": 50.0, "memory_usage_pct": 60.5, "error_rate": 0.01},
        "active_alerts": [
            {"source": "POSTGRESQL", "message": "connection pools limits exceeded"}
        ]
    }
    
    res = client.post("/aiops/telemetry", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "snapshot_id" in data
    assert "root_cause_diagnosis" in data

def test_incidents_endpoints(client):
    # GET list
    res_list = client.get("/aiops/incidents")
    assert res_list.status_code == 200
    assert len(res_list.json()) > 0

    # POST create
    payload = {
        "service_id": "POSTGRESQL",
        "severity": "CRITICAL",
        "summary": "Manual test incident",
        "alerts_log": []
    }
    res_post = client.post("/aiops/incidents", json=payload)
    assert res_post.status_code == 200
    assert "incident_id" in res_post.json()

def test_maintenance_scheduler_endpoint(client):
    payload = {
        "description": "DB software patching",
        "target_service": "POSTGRESQL",
    }
    res = client.post("/aiops/maintenance", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "maintenance_id" in data

def test_feedback_loop_learns(client):
    payload = {
        "snapshot_id": str(uuid.uuid4()),
        "feedback": "SUCCESSFAST: Remediated successfully via automatic connection drain."
    }
    res = client.post("/aiops/feedback", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["learned_metrics"]["healed_effectively"] is True

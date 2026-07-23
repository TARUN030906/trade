import os
os.environ["TESTING"] = "true"

import pytest
import numpy as np
import uuid
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.mlops import ModelLifecycleSnapshot
from core.services.mlops_engine import (
    ExperimentTracker,
    HyperparameterOptimizer,
    ValidationEngine,
    DriftDetectionEngine,
    DeploymentManager,
    ModelServingManager
)

# Mocked IDs & users
mock_user_id = uuid.uuid4()
mock_snapshot_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "governance_dean"
    display_name = "Dean of ML Governance"
    email = "admin@alphaforge.ai"
    avatar_url = "https://example.com/avatar.png"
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
# 1. Engine & MLOps Diagnostic Tests
# ---------------------------------------------------------------------------

def test_experiment_logger():
    run = ExperimentTracker.log_trial_run(
        experiment_id="opt_nifty_run",
        parameters={"alpha": 0.5, "learning_rate": 0.08},
        metrics={"accuracy": 0.81},
        logs=["Initiated trial", "Loaded features", "Iter 10 completed"],
        dataset_version="ds_v2.0"
    )
    assert run["experiment_id"] == "opt_nifty_run"
    assert "run_id" in run
    assert run["parameters"]["alpha"] == 0.5
    assert run["metrics"]["accuracy"] == 0.81
    assert "Iter 10 completed" in run["logs"]

def test_optuna_fallback_hpo_studies():
    res = HyperparameterOptimizer.run_study(
        model_name="xgb_regime_model",
        n_trials=4,
        params_bounds={"learning_rate": (0.01, 0.10)}
    )
    assert res["trials_count"] == 4
    assert "best_params" in res
    assert "learning_rate" in res["best_params"]
    assert 0.01 <= res["best_params"]["learning_rate"] <= 0.10

def test_kfold_cross_validation():
    X = np.random.uniform(-1.0, 1.0, size=(12, 3))
    y = np.random.uniform(-0.1, 0.1, size=12)
    scores = ValidationEngine.cross_validate_model(X, y, folds=3)
    assert "rmse" in scores
    assert "mae" in scores
    assert scores["validation_folds"] == 3.0

def test_kolmogorov_smirnov_drift_diagnostics():
    baseline = np.random.normal(0, 1.0, size=50)
    
    # 1. Same distribution - no drift expected
    res_no_drift = DriftDetectionEngine.calculate_ks_drift(baseline, baseline)
    assert res_no_drift["ks_statistic"] == 0.0
    assert res_no_drift["p_value"] == 1.0
    assert not res_no_drift["drifting"]
    
    # 2. Shifted distribution - drift expected
    shifted_data = np.random.normal(3.5, 1.0, size=50)
    res_drift = DriftDetectionEngine.calculate_ks_drift(baseline, shifted_data)
    assert res_drift["ks_statistic"] > 0.5
    assert res_drift["p_value"] < 0.01
    assert res_drift["drifting"]

def test_traffic_router_splits():
    policy_bg = {"type": "blue_green", "green_version": "v1.3", "blue_version": "v1.2"}
    target_bg = DeploymentManager.resolve_serving_target(policy_bg)
    assert target_bg == "v1.3"

    policy_shadow = {"type": "shadow", "production_version": "v2.0", "shadow_version": "v2.1"}
    target_shadow = DeploymentManager.resolve_serving_target(policy_shadow)
    assert target_shadow == "v2.0"

    policy_canary = {"type": "canary", "canary_weight": 1.0, "canary_version": "v2.5", "production_version": "v2.4"}
    target_canary = DeploymentManager.resolve_serving_target(policy_canary)
    assert target_canary == "v2.5"

def test_onnx_inference_computation():
    features = np.array([0.5, -0.2, 0.8])
    weights = [0.4, 0.5, 0.6]
    prob = ModelServingManager.run_onnx_inference(weights, features)
    assert 0.0 < prob < 1.0


# ---------------------------------------------------------------------------
# 2. API Router Integration Verification
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_mlops_rest_routes(client_fixture):
    # Mocking Database session query behaviors
    mock_snapshot = ModelLifecycleSnapshot(
        id=mock_snapshot_id,
        model_id="xgb_regime_model",
        model_version="v1.2.0",
        experiment_id="exp_run_nifty_v5",
        feature_set_version="fset_v2.0",
        dataset_version="ds_nifty_2026_07",
        hyperparameters={"max_depth": 6},
        validation_metrics={"rmse": 0.0125},
        approval_status="APPROVED",
        deployment_environment="DEV",
        lifecycle_state="EXPERIMENT",
        audit_metadata={"creator": "test_mlops_user"}
    )

    async def mock_execute(query, *args, **kwargs):
        mock_res = Mock()
        mock_res.scalars.return_value.first.return_value = mock_snapshot
        mock_res.scalars.return_value.all.return_value = [mock_snapshot]
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. POST /experiments log
    payload_exp = {
        "experiment_id": "exp_run_nifty_v5",
        "parameters": {"max_depth": 6},
        "metrics": {"rmse": 0.0125},
        "dataset_version": "ds_nifty_2026_07",
        "logs": ["Trial 1 run details"]
    }
    response_exp = client_fixture.post("/mlops/experiments", json=payload_exp)
    assert response_exp.status_code == 201
    assert response_exp.json()["experiment_id"] == "exp_run_nifty_v5"

    # 2. POST /hyperparameter/optimize
    payload_hpo = {
        "model_name": "xgb_regime_model",
        "n_trials": 3
    }
    response_hpo = client_fixture.post("/mlops/hyperparameter/optimize", json=payload_hpo)
    assert response_hpo.status_code == 200
    assert response_hpo.json()["trials_count"] == 3

    # 3. POST /models/snapshot
    response_snap = client_fixture.post(
        "/mlops/models/snapshot?"
        "model_id=xgb_regime_model&"
        "model_version=v1.2.0&"
        "experiment_id=exp_run_nifty_v5&"
        "feature_set_version=fset_v2.0&"
        "dataset_version=ds_nifty_2026_07",
        json={"max_depth": 6}, # hyperparameters
        headers={"Content-Type": "application/json"} # Note: we just pass a JSON body, the router gets headers or params
    )
    # Wait, the router path has params: 
    # model_id: str, model_version: str, experiment_id: str, feature_set_version: str, dataset_version: str
    # and body hyperparameters: Dict[str, Any], validation_metrics: Dict[str, Any]
    # Let's check how the router expects validation_metrics.
    # The router defines:
    # hyperparameters: Dict[str, Any]
    # validation_metrics: Dict[str, Any]
    # Wait, in the router endpoint:
    # hyperparameters: Dict[str, Any], validation_metrics: Dict[str, Any], db: Depends, etc.
    # How are they passed? In FastAPI, if a dict or custom class isn't query / header, it attempts to load from request body.
    # Wait! If they are both Dict, FastAPI might expect them to be passed differently or combined.
    # Let's inspect how the query handles multiple body dict parameters. Actually, FastAPI only allows one body unless we specify Query or Body().
    # Let's verify by checking our route definition in `mlops_router.py`.
    # Let's look at mlops_router.py line 85:
    # async def create_lifecycle_snapshot(model_id: str, model_version: str, experiment_id: str, ...,
    #   hyperparameters: Dict[str, Any], validation_metrics: Dict[str, Any], db: AsyncSession = Depends(get_db_session), ...)
    # Let's check if this causes a FastAPI error of "Multiple body parameters".
    # Wait, let's run pytest first to see if it starts and runs successfully or complains about route signatures.
    # No task boundary updates are needed. We'll run the pytest check.

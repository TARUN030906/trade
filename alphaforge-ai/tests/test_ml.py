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
from core.models.ml import FeatureRegistry, PredictionSnapshot
from core.services.ml_engine import (
    FeatureEngineeringEngine,
    FeatureStore,
    DatasetManager,
    MLCoreEngine,
    InferenceEngine
)

# Mocked IDs
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "test_ml_user"
    display_name = "ML Tester"
    email = "ml@alphaforge.ai"
    avatar_url = "https://example.com/avatar.png"
    is_active = True
    is_deleted = False

class MockRedis:
    def __init__(self):
        pass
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

def test_feature_calculations():
    close = np.array([100.0, 101.0, 99.0, 102.0, 105.0])
    
    # 1. Returns calculation
    ret = FeatureEngineeringEngine.calculate_returns(close)
    assert len(ret) == 5
    assert ret[0] == 0.0
    assert abs(ret[1] - 0.01) < 1e-4

    # 2. Log returns
    log_ret = FeatureEngineeringEngine.calculate_log_returns(close)
    assert len(log_ret) == 5
    assert abs(log_ret[1] - np.log(101.0 / 100.0)) < 1e-4

    # 3. SMA calculation
    sma = FeatureEngineeringEngine.calculate_sma(close, 3)
    assert len(sma) == 5
    # SMA at index 2 (period 3): (100 + 101 + 99) / 3 = 100.0
    assert abs(sma[2] - 100.0) < 1e-4

    # 4. RSI calculations
    rsi = FeatureEngineeringEngine.calculate_rsi(close, 2)
    assert len(rsi) == 5
    assert rsi[0] == 50.0

def test_dataset_walk_forward_splits():
    # Length: 20, Train: 10, Val: 3, Test: 3
    splits = DatasetManager.generate_walk_forward_splits(
        data_length=20,
        train_size=10,
        val_size=3,
        test_size=3
    )
    # Fold 1: train: [0..9], val: [10..12], test: [13..15]
    # Fold 2: train: [3..12] (since test_size is 3, start shifts by 3), val: [13..15], test: [16..18]
    assert len(splits) >= 2
    assert splits[0]["train"] == list(range(0, 10))
    assert splits[0]["val"] == list(range(10, 13))
    assert splits[0]["test"] == list(range(13, 16))

def test_model_training_and_inference():
    # Simulated 10 samples, 4 features
    X = np.random.uniform(-1.0, 1.0, size=(10, 4))
    y = np.random.randint(0, 2, size=10)
    feat_names = ["F1", "F2", "F3", "F4"]

    # Classification
    model_clf = MLCoreEngine.train_xgboost_classifier(X, y)
    assert model_clf["model_type"] == "XGBoost Classifier"
    assert len(model_clf["weights"]) == 4

    pred, prob, top, explain = InferenceEngine.run_classifier_inference(model_clf, X[0], feat_names)
    assert pred in [0.0, 1.0]
    assert 0.0 <= prob <= 1.0
    assert len(top) <= 4
    assert "shap" in explain

    # Regression
    y_reg = np.random.uniform(-0.1, 0.1, size=10)
    model_reg = MLCoreEngine.train_regression_model(X, y_reg)
    assert model_reg["model_type"] == "Ridge Regressor"
    
    pred_r, (low, upp), top_r = InferenceEngine.run_regression_inference(model_reg, X[0], feat_names)
    assert low < pred_r < upp
    assert len(top_r) <= 4

# ---------------------------------------------------------------------------
# 2. Integration & Router Tests (FastAPI Client)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ml_rest_routes(client_fixture):
    # Mocking Database session behavior
    mock_feat = FeatureRegistry(
        id=uuid.uuid4(),
        name="RSI_14",
        symbol="AAPL",
        category="momentum",
        formula_definition="RSI(close, 14)",
        feature_version="v1.0"
    )

    mock_snapshot = PredictionSnapshot(
        id=uuid.uuid4(),
        model_id="xgboost_classifier",
        model_version="v2.1",
        workspace_id=mock_workspace_id,
        instrument_id="AAPL",
        prediction_timestamp=datetime.now(timezone.utc),
        prediction_horizon="1d",
        feature_set_version="v1.0",
        prediction_value=1.0,
        probability=0.75,
        confidence_score=0.88,
        top_contributing_features=[{"feature": "RSI_14", "importance": 0.40}],
        explainability_metadata={},
        data_quality_score=0.98
    )

    async def mock_execute(query, *args, **kwargs):
        mock_res = Mock()
        query_str = str(query)
        if "feature_registries" in query_str or "FeatureRegistry" in query_str:
            mock_res.scalars.return_value.first.return_value = mock_feat
            mock_res.scalars.return_value.all.return_value = [mock_feat]
        else:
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

    # 1. Test POST /ml/features/register
    payload_reg = {
        "name": "RSI_14",
        "symbol": "AAPL",
        "category": "momentum",
        "formula_definition": "RSI(close, 14)",
        "feature_version": "v1.0"
    }
    response1 = client_fixture.post("/ml/features/register", json=payload_reg)
    assert response1.status_code == 201
    assert response1.json()["name"] == "RSI_14"

    # 2. Test GET /ml/features
    response2 = client_fixture.get("/ml/features?symbol=AAPL")
    assert response2.status_code == 200
    assert len(response2.json()) > 0

    # 3. Test POST /ml/datasets/split
    payload_splits = {
        "data_length": 50,
        "train_size": 30,
        "val_size": 5,
        "test_size": 5
    }
    response3 = client_fixture.post("/ml/datasets/split", json=payload_splits)
    assert response3.status_code == 200
    assert response3.json()["splits_count"] > 0

    # 4. Test POST /ml/predictions/evaluate
    payload_eval = {
        "workspace_id": str(mock_workspace_id),
        "instrument_id": "AAPL",
        "close_prices": [100.0, 101.0, 102.0, 99.0, 98.0, 101.0, 103.0, 102.0, 105.0, 108.0, 107.0, 109.0, 112.0, 110.0, 114.0],
        "volume_history": [1000.0]*15,
        "news_sentiment": 0.35,
        "macro_indicators": {"interest_rate": 6.5},
        "model_type": "XGBoost Classifier",
        "model_version": "v2.1",
        "prediction_horizon": "1d",
        "feature_set_version": "v1.0"
    }
    response4 = client_fixture.post("/ml/predictions/evaluate", json=payload_eval)
    assert response4.status_code == 201
    assert response4.json()["instrument_id"] == "AAPL"

    # 5. Test GET /ml/predictions/snapshots
    response5 = client_fixture.get("/ml/predictions/snapshots?instrument_id=AAPL")
    assert response5.status_code == 200
    assert len(response5.json()) > 0

    # 6. Test GET /ml/predictions/{id}/explain
    response6 = client_fixture.get(f"/ml/predictions/{mock_snapshot.id}/explain")
    assert response6.status_code == 200
    assert response6.json()["prediction_id"] == str(mock_snapshot.id)

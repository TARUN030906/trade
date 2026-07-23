import os
import sys

# Setup environment variables
os.environ["TESTING"] = "true"

# Ensure apps/api directory is in PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

from apps.api.main import app
from core.database.session import get_db
from core.services.research.dataset_registry import DatasetRegistryService
from core.services.research.feature_engine import FeatureEngineeringEngine
from core.services.research.experiment_manager import ExperimentManagerService
from core.services.research.notebook_manager import NotebookManagerService
from core.services.research.publishing_engine import PublishingEngineService

# 1. Feature Engineering Unit Tests
def test_feature_engineering_lags_and_rolling():
    mock_data = [
        {"timestamp": "2026-07-01", "close": 100.0},
        {"timestamp": "2026-07-02", "close": 102.0},
        {"timestamp": "2026-07-03", "close": 101.0},
        {"timestamp": "2026-07-04", "close": 105.0},
    ]

    pipeline_config = {
        "lags": {"close": [1]},
        "rolling": {"close": [{"window": 2, "metric": "mean"}]},
        "indicators": ["SMA"],
        "sma_period": 2
    }

    transformed = FeatureEngineeringEngine.generate_features(mock_data, pipeline_config)
    assert len(transformed) == 4
    
    # Check lag features
    assert transformed[0]["close_lag_1"] is None
    assert transformed[1]["close_lag_1"] == 100.0
    assert transformed[2]["close_lag_1"] == 102.0
    
    # Check rolling mean (window=2)
    assert transformed[0]["close_roll_mean_2"] is None
    assert transformed[1]["close_roll_mean_2"] == (100.0 + 102.0) / 2
    assert transformed[2]["close_roll_mean_2"] == (102.0 + 101.0) / 2

    # Check SMA
    assert transformed[0]["sma"] is None
    assert transformed[1]["sma"] == 101.0 # (100+102)/2


def test_feature_engineering_rsi():
    mock_data = [
        {"timestamp": "2026-07-01", "close": 10.0},
        {"timestamp": "2026-07-02", "close": 12.0},
        {"timestamp": "2026-07-03", "close": 11.0},
        {"timestamp": "2026-07-04", "close": 15.0},
        {"timestamp": "2026-07-05", "close": 14.0},
    ]
    pipeline_config = {
        "indicators": ["RSI"],
        "rsi_period": 3
    }
    transformed = FeatureEngineeringEngine.generate_features(mock_data, pipeline_config)
    assert len(transformed) == 5
    assert "rsi" in transformed[4]


# 2. Notebook Code execution Unit Tests
def test_notebook_cell_execution():
    # Regular command
    code = "x = 5\ny = x * 2\nprint(y)"
    res = NotebookManagerService.execute_cell_code(code)
    assert res["status"] == "SUCCESS"
    assert "10" in res["output"]

    # Sandbox gated command
    bad_code = "import os\nos.system('rm -rf /')"
    res_bad = NotebookManagerService.execute_cell_code(bad_code)
    assert res_bad["status"] == "ERROR"
    assert "PermissionError" in res_bad["output"]


# 3. Router Integration and mock dependencies tests
@pytest.fixture
def mock_db():
    db = AsyncMock()
    # Mock return values for list / scalar selects
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    db.execute.return_value = mock_result
    yield db

@pytest.fixture
def test_client(mock_db):
    app.dependency_overrides[get_db] = lambda: mock_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

def test_research_router_endpoints(test_client):
    # Test Create Workspace Endpoint
    w_payload = {
        "user_id": str(uuid.uuid4()),
        "name": "Alpha-Test-Project",
        "description": "Integration test dataset",
        "workspace_type": "PRIVATE"
    }
    response = test_client.post("/research/workspaces", json=w_payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Test Register Dataset Endpoint
    d_payload = {
        "workspace_id": str(uuid.uuid4()),
        "name": "Binance-Ticks",
        "description": "BTCUSDT order book snapshots",
        "data_type": "OrderBook",
        "import_source": "Binance-WS",
        "schema_definition": {"timestamp": "datetime", "bid": "float"}
    }
    response = test_client.post("/research/datasets", json=d_payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Test Feature Engineering transform Endpoint
    feat_payload = {
        "data": [{"timestamp": "2026-07-01", "close": 150.0}, {"timestamp": "2026-07-02", "close": 152.0}],
        "pipeline_definition": {
            "lags": {"close": [1]}
        }
    }
    response = test_client.post("/research/features/execute", json=feat_payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["features_count"] == 2

import os
os.environ["TESTING"] = "true"

import pytest
import numpy as np
import uuid
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.optimization import PortfolioConstraint, OptimizationProposal
from core.services.optimization_engine import (
    OptimizationEngine,
    PositionSizer,
    CapitalAllocationManager,
    RebalancingEngine,
    BenchmarkEngine
)

# Mocked IDs
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()
mock_portfolio_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "test_opt_user"
    display_name = "Opt Tester"
    email = "opt@alphaforge.ai"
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

@pytest.fixture
def client_fixture():
    # Override authentication dependencies
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    from core.dependencies.auth import get_current_active_user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

# ---------------------------------------------------------------------------
# 1. Engine & Math Tests
# ---------------------------------------------------------------------------

def test_returns_and_covariance_estimation():
    returns_history = {
        "AAPL": [0.01, -0.005, 0.02, -0.01, 0.005, 0.015],
        "MSFT": [0.008, 0.002, -0.004, 0.01, 0.005, -0.002]
    }
    symbols, mu, sigma = OptimizationEngine.estimate_returns_and_covariance(returns_history)
    
    assert len(symbols) == 2
    assert "AAPL" in symbols
    assert "MSFT" in symbols
    
    # Check that covariance matrix is daily annualized (shape n x n)
    assert sigma.shape == (2, 2)
    assert len(mu) == 2
    # Since returns are scaled, maximum returns validation uses upper cap < 3.0
    assert np.all(mu > -1.0) and np.all(mu < 3.0)

def test_optimization_objectives():
    returns_history = {
        "AAPL": [0.01, 0.02, -0.01, 0.005, 0.015, -0.005, 0.03, 0.01, -0.01, 0.015],
        "MSFT": [0.005, 0.008, -0.003, 0.002, 0.01, 0.004, 0.015, 0.006, -0.005, 0.008],
        "TSLA": [0.02, 0.03, -0.025, 0.01, 0.04, -0.015, 0.05, 0.02, -0.02, 0.025]
    }
    current_alloc = {"AAPL": 0.33, "MSFT": 0.33, "TSLA": 0.34}

    # Test Maximum Sharpe Ratio
    res_sharpe = OptimizationEngine.optimize(
        model_name="Maximum Sharpe Ratio",
        symbol_returns_history=returns_history,
        current_allocation=current_alloc,
        min_weight=0.0,
        max_weight=0.60
    )
    assert len(res_sharpe["weights"]) == 3
    assert abs(sum(res_sharpe["weights"].values()) - 1.0) < 1e-4

    # Test Minimum Variance
    res_minvar = OptimizationEngine.optimize(
        model_name="Minimum Variance",
        symbol_returns_history=returns_history,
        current_allocation=current_alloc
    )
    assert len(res_minvar["weights"]) == 3
    assert abs(sum(res_minvar["weights"].values()) - 1.0) < 1e-4

    # Test Equal Weight
    res_eq = OptimizationEngine.optimize(
        model_name="Equal Weight",
        symbol_returns_history=returns_history,
        current_allocation=current_alloc
    )
    for w in res_eq["weights"].values():
        assert abs(w - 0.3333) < 0.01

def test_position_sizing_and_kelly():
    f_kelly = PositionSizer.calculate_kelly_fraction(win_rate=0.55, win_loss_ratio=1.5)
    assert abs(f_kelly - 0.125) < 1e-4

    returns = {
        "A": [0.01, -0.01, 0.01],
        "B": [0.05, -0.05, 0.05]
    }
    vol_weights = PositionSizer.calculate_volatility_based_weights(returns)
    assert vol_weights["A"] > vol_weights["B"]

def test_capital_allocation():
    metrics = CapitalAllocationManager.evaluate_capital_metrics(
        free_cash=40000.0,
        allocated_capital=60000.0,
        margin_required=15000.0
    )
    assert metrics["available_capital"] == 40000.0
    assert metrics["total_capital"] == 100000.0
    assert metrics["capital_utilization"] == 0.60
    assert metrics["margin_utilization"] == 0.15

def test_rebalancing_trades():
    current_w = {"AAPL": 0.40, "MSFT": 0.60}
    target_w = {"AAPL": 0.60, "MSFT": 0.40}
    prices = {"AAPL": 150.0, "MSFT": 200.0}
    
    trades = RebalancingEngine.generate_rebalance_orders(
        portfolio_value=100000.0,
        current_weights=current_w,
        target_weights=target_w,
        asset_prices=prices
    )
    
    assert len(trades) == 2
    buy_trade = next(t for t in trades if t["symbol"] == "AAPL")
    assert buy_trade["side"] == "buy"
    assert buy_trade["qty"] == 133

    sell_trade = next(t for t in trades if t["symbol"] == "MSFT")
    assert sell_trade["side"] == "sell"
    assert sell_trade["qty"] == 100

# ---------------------------------------------------------------------------
# 2. Integration & Router Tests (FastAPI Client)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_optimization_rest_routes(client_fixture):
    # Mocking Database session behavior
    mock_constraint = PortfolioConstraint(
        id=uuid.uuid4(),
        portfolio_id=mock_portfolio_id,
        workspace_id=mock_workspace_id,
        min_weight=0.0,
        max_weight=0.50,
        sector_limits={"Technology": 0.40},
        asset_class_limits={"Equity": 0.80},
        leverage_limit=1.2,
        max_turnover=0.30,
        max_transaction_cost=300.0,
        custom_rules={},
        is_active=True
    )

    mock_proposal = OptimizationProposal(
        id=uuid.uuid4(),
        portfolio_id=mock_portfolio_id,
        workspace_id=mock_workspace_id,
        objective_function="Maximum Sharpe Ratio",
        optimization_model="MVO",
        constraints_applied=[],
        current_allocation={"AAPL": 0.50, "MSFT": 0.50},
        recommended_allocation={"AAPL": 0.40, "MSFT": 0.60},
        suggested_trades=[],
        expected_return=0.15,
        expected_volatility=0.12,
        sharpe_ratio=1.2,
        diversification_score=0.8,
        tracking_error=0.04,
        confidence_score=0.9,
        status="pending",
        created_at=datetime.now(timezone.utc)
    )

    async def mock_execute(query, *args, **kwargs):
        mock_res = Mock()
        query_str = str(query)
        if "portfolio_constraints" in query_str or "PortfolioConstraint" in query_str:
            mock_res.scalars.return_value.first.return_value = mock_constraint
        else:
            mock_res.scalars.return_value.first.return_value = mock_proposal
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /optimization/proposals
    payload = {
        "portfolio_id": str(mock_portfolio_id),
        "workspace_id": str(mock_workspace_id),
        "cash": 50000.0,
        "positions": [
            {"symbol": "AAPL", "market_value": 30000.0, "is_long": True, "margin_required": 6000.0},
            {"symbol": "MSFT", "market_value": 20000.0, "is_long": True, "margin_required": 4000.0}
        ],
        "portfolio_returns": [0.01, -0.005, 0.015],
        "symbol_returns": {
            "AAPL": [0.012, -0.008, 0.020],
            "MSFT": [0.008, -0.002, 0.010]
        },
        "benchmark_returns": [0.009, -0.004, 0.012],
        "objective_function": "Maximum Sharpe Ratio",
        "optimization_model": "MVO",
        "min_weight": 0.05,
        "max_weight": 0.85,
        "leverage_limit": 1.2,
        "max_turnover": 0.50
    }

    response = client_fixture.post("/optimization/proposals", json=payload)
    if response.status_code == 307:
        # Resolve any temp redirect
        redirect_url = response.headers.get("Location")
        response = client_fixture.post(redirect_url, json=payload)

    assert response.status_code == 201
    assert response.json()["objective_function"] == "Maximum Sharpe Ratio"

    # 2. Test GET /optimization/constraints
    response2 = client_fixture.get(f"/optimization/constraints?portfolio_id={mock_portfolio_id}")
    if response2.status_code == 307:
        redirect_url = response2.headers.get("Location")
        response2 = client_fixture.get(redirect_url)
    assert response2.status_code == 200
    assert response2.json()["min_weight"] == 0.0

    # 3. Test POST /optimization/proposals/{id}/approve
    response3 = client_fixture.post(f"/optimization/proposals/{mock_proposal.id}/approve")
    if response3.status_code == 307:
        redirect_url = response3.headers.get("Location")
        response3 = client_fixture.post(redirect_url)
    assert response3.status_code == 200
    assert response3.json()["status"] == "approved"

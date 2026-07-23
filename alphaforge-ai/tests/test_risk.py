import os
os.environ["TESTING"] = "true"
import pytest
import uuid
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.risk import RiskPolicy, RiskAssessmentSnapshot
from core.services.risk_engine import (
    ExposureEngine,
    VaREngine,
    CorrelationEngine,
    ScenarioAnalysisEngine,
    LimitManager,
    RiskGovernanceEngine
)

# Mocked IDs
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()
mock_portfolio_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "test_risk_user"
    display_name = "Risk Tester"
    email = "test@alphaforge.ai"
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
def client():
    # Override authentication dependencies
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    from core.dependencies.auth import get_current_active_user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

# ---------------------------------------------------------------------------
# 1. Unit Tests for Exposure Engine
# ---------------------------------------------------------------------------
def test_exposure_engine():
    positions = [
        {"symbol": "AAPL", "market_value": 50000.0, "is_long": True, "margin_required": 10000.0},
        {"symbol": "MSFT", "market_value": 30000.0, "is_long": True, "margin_required": 6000.0},
        {"symbol": "TSLA", "market_value": 20000.0, "is_long": False, "margin_required": 5000.0} # Short
    ]
    cash = 40000.0
    
    res = ExposureEngine.calculate_exposures(positions, cash)
    
    # Net = 50k + 30k - 20k = 60k
    # Equity = cash + Net = 40k + 60k = 100k
    # Gross = 50k + 30k + 20k = 100k
    # Leverage = Gross / Equity = 100k / 100k = 1.0x
    # Margin util = 21k / 100k = 21%
    assert res["net_exposure"] == 60000.0
    assert res["gross_exposure"] == 100000.0
    assert res["equity"] == 100000.0
    assert res["leverage"] == 1.0
    assert res["margin_utilization"] == 0.21
    
    # Check sector allocation
    assert res["sector_exposure"]["Technology"] == 0.8  # AAPL (50k) + MSFT (30k) = 80k/100k
    assert res["sector_exposure"]["Consumer Cyclical"] == 0.2  # TSLA (20k) = 20k/100k


# ---------------------------------------------------------------------------
# 2. Unit Tests for VaR & CVaR Engine
# ---------------------------------------------------------------------------
def test_var_cvar_engine():
    # Simulated returns
    returns = [0.01, -0.02, 0.03, -0.01, 0.02, -0.04, 0.015, -0.005, 0.025, -0.015, -0.03, 0.01, 0.005, -0.008, 0.012]
    equity = 100000.0
    
    # 1. Historical VaR
    var_h, cvar_h = VaREngine.calculate_historical(returns, equity, 0.90)
    assert var_h > 0
    assert cvar_h >= var_h
    
    # 2. Parametric VaR
    var_p, cvar_p = VaREngine.calculate_parametric(returns, equity, 0.90)
    assert var_p > 0
    assert cvar_p >= var_p

    # 3. Monte Carlo VaR
    var_m, cvar_m = VaREngine.calculate_monte_carlo(returns, equity, 0.90, simulations_count=500)
    assert var_m > 0
    assert cvar_m >= var_m

    # 4. Volatility metrics
    vol_metrics = VaREngine.calculate_volatility_metrics(returns)
    assert vol_metrics["volatility"] > 0
    assert vol_metrics["downside_deviation"] > 0


# ---------------------------------------------------------------------------
# 3. Unit Tests for Correlation Engine
# ---------------------------------------------------------------------------
def test_correlation_engine():
    returns_history = {
        "AAPL": [0.01, 0.02, -0.01, 0.03, -0.02],
        "MSFT": [0.008, 0.025, -0.005, 0.028, -0.018]
    }
    
    res = CorrelationEngine.calculate_portfolio_correlations(returns_history)
    assert "AAPL" in res["correlation_matrix"]
    # AAPL vs MSFT should be highly positive matching the mock series
    assert res["correlation_matrix"]["AAPL"]["MSFT"] > 0.8
    assert res["diversification_score"] >= 0.0


# ---------------------------------------------------------------------------
# 4. Scenario Shocks and Policy Limits Managers
# ---------------------------------------------------------------------------
def test_scenario_shocks_and_limit_manager():
    positions = [
        {"symbol": "AAPL", "market_value": 80000.0, "is_long": True, "margin_required": 16000.0},
        {"symbol": "MSFT", "market_value": 15000.0, "is_long": True, "margin_required": 3000.0}
    ]
    cash = 25000.0
    
    # Total portfolio value = 120k
    # Apple position size = 80k/120k = 66.7%
    res_scenarios = ScenarioAnalysisEngine.run_scenarios(positions, cash)
    assert "Market Crash" in res_scenarios
    assert res_scenarios["Market Crash"]["pnl_impact"] < 0
    assert res_scenarios["Market Crash"]["margin_impact"] > 0
    
    # Policies limit manager checks
    policy = RiskPolicy(
        workspace_id=mock_workspace_id,
        name="Strict Policy Rules",
        max_position_size=0.30, # Max position size 30%
        max_daily_loss_pct=0.05,
        max_portfolio_loss_pct=0.15,
        max_drawdown_pct=0.10,
        max_sector_exposure_pct=0.45,
        max_leverage=2.5,
        max_concurrent_positions=8
    )

    exposures = ExposureEngine.calculate_exposures(positions, cash)
    violations = LimitManager.evaluate_limits(
        policy=policy,
        exposure_metrics=exposures,
        drawdown_pct=0.12, # Exceeds max drawdown 10%
        concurrent_positions=2
    )
    
    # We expect:
    # 1. max drawdown violated (12% > 10%)
    # 2. AAPL size violated (66.7% > 30%)
    # 3. Technology sector violated (95/120 = 79.1% > 45%)
    rules_violated = [v["rule"] for v in violations]
    assert "max_drawdown" in rules_violated
    assert "max_position_size" in rules_violated
    assert "max_sector_exposure" in rules_violated


# ---------------------------------------------------------------------------
# 5. REST Route Integration Tests
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_risk_evaluate_and_assessments_endpoints(client):
    mock_snap = RiskAssessmentSnapshot(
        id=uuid.uuid4(),
        portfolio_id=mock_portfolio_id,
        workspace_id=mock_workspace_id,
        timestamp=datetime.now(timezone.utc),
        gross_exposure=80000.0,
        net_exposure=60000.0,
        sector_exposure={"Technology": 0.50},
        asset_allocation={"Equity": 0.70},
        var_metrics={"var_parametric_95": 2500},
        diversification_score=0.85,
        policy_violations=[],
        scenario_analysis={},
        stress_test={},
        overall_risk_score=20.0,
        confidence=0.91,
        mitigation_recommendations=["Risk levels normal."],
        created_at=datetime.now(timezone.utc)
    )

    mock_policy = RiskPolicy(
        id=uuid.uuid4(),
        workspace_id=mock_workspace_id,
        name="Integrate Risk System Policy",
        max_position_size=0.25,
        max_daily_loss_pct=0.08,
        max_portfolio_loss_pct=0.20,
        max_drawdown_pct=0.12,
        max_sector_exposure_pct=0.40,
        max_leverage=4.0,
        max_concurrent_positions=12,
        is_active=True
    )

    async def mock_execute(query, *args, **kwargs):
        mock_result = Mock()
        query_str = str(query)
        if "risk_policies" in query_str or "RiskPolicy" in query_str:
            mock_result.scalars.return_value.first.return_value = mock_policy
            mock_result.scalar_one_or_none.return_value = mock_policy
        else:
            mock_result.scalars.return_value.first.return_value = mock_snap
            mock_result.scalars.return_value.all.return_value = [mock_snap]
            mock_result.scalar_one_or_none.return_value = mock_snap
        return mock_result

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /risk/evaluate
    payload = {
        "portfolio_id": str(mock_portfolio_id),
        "workspace_id": str(mock_workspace_id),
        "cash": 40000.0,
        "positions": [
            { "symbol": "AAPL", "market_value": 50000.0, "is_long": True, "margin_required": 10000.0 },
            { "symbol": "MSFT", "market_value": 30000.0, "is_long": True, "margin_required": 6000.0 }
        ],
        "portfolio_returns": [0.01, -0.02, 0.03, -0.015, 0.008],
        "symbol_returns": {
            "AAPL": [0.015, -0.025, 0.035, -0.020, 0.010],
            "MSFT": [0.008, -0.018, 0.025, -0.010, 0.006]
        },
        "peak_value": 110000.0,
        "current_value": 105000.0
      }

    response = client.post("/risk/evaluate", json=payload)
    assert response.status_code == 201

    # 2. Test GET /risk/assessments/latest
    response2 = client.get(f"/risk/assessments/latest?portfolio_id={mock_portfolio_id}")
    assert response2.status_code == 200
    assert response2.json()["portfolio_id"] == str(mock_portfolio_id)

    # 3. Test GET /risk/assessments
    response3 = client.get(f"/risk/assessments?portfolio_id={mock_portfolio_id}")
    assert response3.status_code == 200
    assert len(response3.json()) > 0

    # 4. Test GET /risk/policies/active
    response4 = client.get(f"/risk/policies/active?workspace_id={mock_workspace_id}")
    assert response4.status_code == 200
    assert response4.json()["name"] == "Integrate Risk System Policy"

import pytest
import os
import sys
import uuid
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime, timezone

# Setup environment variables
os.environ["TESTING"] = "true"

# Ensure apps/api directory is in PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from apps.api.main import app
from apps.api.core.services.strategy.risk_validation import RiskValidationService
from apps.api.core.services.strategy.portfolio_replication import PortfolioReplicationEngine
from apps.api.core.services.strategy.performance_verification import PerformanceVerificationEngine
from apps.api.core.services.strategy.leaderboard import LeaderboardEngine

class MockModel:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

@pytest.mark.asyncio
async def test_risk_validation_emergency_stop():
    # Mock database session return values
    db_mock = AsyncMock()
    
    # 1. Mock Subscription
    sub = MockModel(id=uuid.uuid4(), follower_id=uuid.uuid4(), strategy_id=uuid.uuid4(), status="ACTIVE")
    # 2. Mock Copy Trading Configuration with emergency stop active
    config = MockModel(
        id=uuid.uuid4(),
        subscription_id=sub.id,
        max_allocation=5000.0,
        exposure_limits={"max_position_pct": 0.20},
        stop_copy_drawdown_pct=0.15,
        emergency_stop=True
    )
    
    # Configure mock execute responses
    first_res = MagicMock()
    first_res.scalar_one_or_none.return_value = sub
    
    second_res = MagicMock()
    second_res.scalar_one_or_none.return_value = config
    
    db_mock.execute.side_effect = [first_res, second_res]
    
    valid, err = await RiskValidationService.validate_copy_trade(
        db=db_mock,
        subscription_id=sub.id,
        proposed_symbol="AAPL",
        proposed_notional_value=1000.0,
        current_drawdown_pct=0.0
    )
    
    assert not valid
    assert "Emergency Stop" in err

@pytest.mark.asyncio
async def test_risk_validation_drawdown_breach():
    db_mock = AsyncMock()
    
    sub = MockModel(id=uuid.uuid4(), follower_id=uuid.uuid4(), strategy_id=uuid.uuid4(), status="ACTIVE")
    config = MockModel(
        id=uuid.uuid4(),
        subscription_id=sub.id,
        max_allocation=5000.0,
        exposure_limits={"max_position_pct": 0.20},
        stop_copy_drawdown_pct=0.10, # 10% limit
        emergency_stop=False
    )
    
    first_res = MagicMock()
    first_res.scalar_one_or_none.return_value = sub
    
    second_res = MagicMock()
    second_res.scalar_one_or_none.return_value = config
    
    db_mock.execute.side_effect = [first_res, second_res]
    
    # Simulating a current drawdown of 12%, which is > limit of 10%
    valid, err = await RiskValidationService.validate_copy_trade(
        db=db_mock,
        subscription_id=sub.id,
        proposed_symbol="TSLA",
        proposed_notional_value=800.0,
        current_drawdown_pct=0.12
    )
    
    assert not valid
    assert "drawdown limit" in err
    assert sub.status == "PAUSED" # Auto-paused triggered

@pytest.mark.asyncio
async def test_risk_validation_max_allocation_exceeded():
    db_mock = AsyncMock()
    
    sub = MockModel(id=uuid.uuid4(), follower_id=uuid.uuid4(), strategy_id=uuid.uuid4(), status="ACTIVE")
    config = MockModel(
        id=uuid.uuid4(),
        subscription_id=sub.id,
        max_allocation=2000.0, # max allocation limit $2000
        exposure_limits={"max_position_pct": 0.30},
        stop_copy_drawdown_pct=0.15,
        emergency_stop=False
    )
    
    first_res = MagicMock()
    first_res.scalar_one_or_none.return_value = sub
    
    second_res = MagicMock()
    second_res.scalar_one_or_none.return_value = config
    
    db_mock.execute.side_effect = [first_res, second_res]
    
    # Simulating a proposed trade size of $2500, which exceeds max_allocation of $2000
    valid, err = await RiskValidationService.validate_copy_trade(
        db=db_mock,
        subscription_id=sub.id,
        proposed_symbol="NVDA",
        proposed_notional_value=2500.0,
        current_drawdown_pct=0.01
    )
    
    assert not valid
    assert "maximum allocation" in err

@pytest.mark.asyncio
async def test_portfolio_replication_scaling():
    db_mock = AsyncMock()
    
    strategy_id = uuid.uuid4()
    follower_id = uuid.uuid4()
    
    # Subscription configuration
    # capital_allocation = 10000, creator_capital = 100000. Risk Scale = 1.5x
    # Allocation Ratio = 10000 / 100000 = 0.1
    # Multiplier = 0.1 * 1.5 = 0.15
    # For creator_qty of 100 shares, follower replicated_qty should be 15 shares.
    sub = MockModel(
        id=uuid.uuid4(),
        follower_id=follower_id,
        strategy_id=strategy_id,
        capital_allocation=10000.0,
        risk_scale=1.5,
        status="ACTIVE"
    )
    config = MockModel(
        id=uuid.uuid4(),
        subscription_id=sub.id,
        max_allocation=5000.0,
        stop_copy_drawdown_pct=0.20,
        emergency_stop=False,
        exposure_limits={"max_position_pct": 0.30}
    )
    follower_acc = MockModel(
        id=follower_id,
        balance=25000.0
    )
    
    # Mocking sequential DB fetches inside replicate_trade:
    # 1. Query subscriptions
    sub_res = MagicMock()
    sub_res.scalars.return_value.all.return_value = [sub]
    
    # 2. Risk check - subscription fetch (inside validate_copy_trade)
    sub_chk_res = MagicMock()
    sub_chk_res.scalar_one_or_none.return_value = sub
    
    # 3. Risk check - config fetch (inside validate_copy_trade)
    cfg_chk_res = MagicMock()
    cfg_chk_res.scalar_one_or_none.return_value = config
    
    # 4. Risk check - account fetch (inside validate_copy_trade)
    acc_chk_res = MagicMock()
    acc_chk_res.scalar_one_or_none.return_value = follower_acc
    
    # 5. Replicater - account fetch (inside replicate_trade after validation passes)
    acc_repl_res = MagicMock()
    acc_repl_res.scalar_one_or_none.return_value = follower_acc
    
    # 6. Replicater - position check
    pos_repl_res = MagicMock()
    pos_repl_res.scalar_one_or_none.return_value = None
    
    db_mock.execute.side_effect = [
        sub_res, 
        sub_chk_res, 
        cfg_chk_res, 
        acc_chk_res, 
        acc_repl_res, 
        pos_repl_res
    ]
    
    creator_trade = {
        "symbol": "AAPL",
        "side": "BUY",
        "qty": 100.0,
        "price": 150.0,
        "creator_capital": 100000.0
    }
    
    reports = await PortfolioReplicationEngine.replicate_trade(db_mock, strategy_id, creator_trade)
    
    assert len(reports) == 1
    rep = reports[0]
    assert rep["status"] == "SUCCESS"
    assert rep["replicated_qty"] == 15.0 # (100 * 0.1 * 1.5)
    assert rep["notional_value"] == 2250.0 # (15.0 * 150.0)

def test_leaderboard_scoring():
    snapshot = MockModel(
        historical_return=0.25, # 25%
        sharpe_ratio=2.2,
        num_subscribers=99
    )
    score = LeaderboardEngine.calculate_score(snapshot)
    assert score > 0.0
    # Expected: (0.25 * 40.0) + (2.2 * 40.0) + (log(100) * 20.0)
    # 10.0 + 88.0 + log(100) * 20.0 = 98.0 + 4.6 * 20.0 (using base-e log1p)
    assert score >= 100.0

from database import get_db_session
from redis_client import get_redis_client

@pytest.fixture
def client():
    async def mock_db_session():
        db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db.execute.return_value = mock_result
        yield db

    async def mock_redis_client():
        redis_mock = AsyncMock()
        redis_mock.zrevrange.return_value = []
        yield redis_mock

    app.dependency_overrides[get_db_session] = mock_db_session
    app.dependency_overrides[get_redis_client] = mock_redis_client
    
    with TestClient(app) as c:
        yield c
        
    app.dependency_overrides.clear()

def test_marketplace_routes_exist(client):
    # Retrieve strategies list endpoint
    response = client.get("/marketplace/strategies")
    assert response.status_code == 200
    
    # Retrieve leaderboard list endpoint
    leader_res = client.get("/marketplace/leaderboard")
    assert leader_res.status_code == 200

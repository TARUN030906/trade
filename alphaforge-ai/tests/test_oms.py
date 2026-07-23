import pytest
import os
import sys

# Setup environment variables
os.environ["TESTING"] = "true"

# Ensure apps/api directory is in PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai", "apps", "api"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai"))

from fastapi.testclient import TestClient
from apps.api.main import app
from apps.api.core.services.oms.models import OrderRequest, AssetType, OrderSide, OrderType, TimeInForce, OrderStatus
from apps.api.core.services.oms.validation import ValidationEngine
from apps.api.core.services.oms.simulator import ExecutionSimulator
from apps.api.core.services.oms.manager import OrderManager

class MockPosition:
    def __init__(self, market_value):
        self.market_value = market_value

@pytest.fixture
def client():
    # Fast client setup bypassing background loops due to TESTING=true
    with TestClient(app) as c:
        yield c

def test_validation_insufficient_funds():
    validator = ValidationEngine()
    import uuid
    from apps.api.core.services.oms.models import OMSOrder
    
    order = OMSOrder(
        id=str(uuid.uuid4()),
        portfolio_id="test_port",
        symbol="TSLA",
        asset_type=AssetType.EQUITY,
        side=OrderSide.BUY,
        type=OrderType.LIMIT,
        quantity=100,
        remaining_quantity=100,
        price=200.0, # 100 * 200 = 20000
        time_in_force=TimeInForce.DAY,
        broker_id="mock_broker"
    )
    
    # Total portfolio is cash ($5000) + AAPL position ($1,000,000) = $1,005,000
    # Ratio: 20000 / 1005080 = 2% (passes 50% concentration limit).
    # Then cash ($5000) is insufficient to cover order value ($20000), triggering buying power failure.
    current_positions = {
        "AAPL": MockPosition(1000000.0)
    }
    
    valid, err = validator.validate_order(order, 5000.0, current_positions, 200.0, 200.0)
    assert not valid
    assert "Insufficient buying power" in err

def test_validation_passed():
    validator = ValidationEngine()
    import uuid
    from apps.api.core.services.oms.models import OMSOrder
    
    order = OMSOrder(
        id=str(uuid.uuid4()),
        portfolio_id="test_port",
        symbol="TSLA",
        asset_type=AssetType.EQUITY,
        side=OrderSide.BUY,
        type=OrderType.LIMIT,
        quantity=10,
        remaining_quantity=10,
        price=200.0, # 10 * 200 = 2000
        time_in_force=TimeInForce.DAY,
        broker_id="mock_broker"
    )
    
    # Total portfolio is cash ($3000) + AAPL position ($100,000) = $103,000
    # Exposure ratio: 2000 / 103000 = 1.9% (below 50%)
    # Required cash is 2000. Available is 3000. Under limit.
    current_positions = {
        "AAPL": MockPosition(100000.0)
    }
    
    valid, err = validator.validate_order(order, 3000.0, current_positions, 200.0, 200.0)
    assert valid
    assert err is None

def test_simulator_limit_triggers():
    simulator = ExecutionSimulator()
    simulator.settings.enabled = True
    
    import uuid
    from apps.api.core.services.oms.models import OMSOrder
    
    order = OMSOrder(
        id=str(uuid.uuid4()),
        portfolio_id="test_port",
        symbol="AAPL",
        asset_type=AssetType.EQUITY,
        side=OrderSide.BUY,
        type=OrderType.LIMIT,
        quantity=10,
        remaining_quantity=10,
        price=150.0,
        time_in_force=TimeInForce.DAY,
        broker_id="mock_broker"
    )
    
    # 1. Price is high: should not trigger
    q, p, slip, comm = simulator.simulate_fill(order, 155.0, 154.9, 155.1)
    assert q == 0.0
    
    # 2. Price is low: triggers limit order
    q, p, slip, comm = simulator.simulate_fill(order, 148.0, 147.9, 148.1)
    assert q > 0.0
    assert p <= 150.0

@pytest.mark.asyncio
async def test_order_manager_workflow():
    manager = OrderManager()
    
    req = OrderRequest(
        portfolio_id="test_portfolio",
        symbol="AAPL",
        asset_type=AssetType.EQUITY,
        side=OrderSide.BUY,
        type=OrderType.LIMIT,
        quantity=10,
        price=150.0,
        time_in_force=TimeInForce.DAY,
        broker_id="mock_broker"
    )
    
    # Place order
    success, err, report = await manager.place_order(
        req, portfolio_cash=100000.0, current_positions={}, current_price=150.0, reference_price=150.0
    )
    
    assert success
    assert err is None
    assert report.order_id is not None
    assert report.status in (OrderStatus.FILLED, OrderStatus.SUBMITTED, OrderStatus.PARTIALLY_FILLED)
    
    # Check Active orders
    active = manager.get_active_orders()
    if active:
        # Request cancel
        ok_cancel, err_cancel, cancel_report = await manager.cancel_order(active[0].id)
        assert ok_cancel
        assert cancel_report.status == OrderStatus.CANCELLED
        assert len(manager.get_active_orders()) == 0

def test_api_oms_routes(client):
    req_body = {
        "portfolio_id": "test_portfolio",
        "symbol": "AAPL",
        "asset_type": "EQUITY",
        "side": "BUY",
        "type": "LIMIT",
        "quantity": 10,
        "price": 150.0,
        "time_in_force": "DAY",
        "broker_id": "mock_broker"
    }
    
    response = client.post("/oms/order", json=req_body)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert "order_id" in data

import os
os.environ["TESTING"] = "true"

import pytest
from datetime import datetime
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.core.services.portfolio.models import (
    PaperOrder, OrderSide, OrderType, OrderStatus, AssetType, TradeRecord, PositionSide
)
from apps.api.core.services.portfolio.ledger import CostBasisCalculator
from apps.api.core.services.portfolio.validation import validate_order
from apps.api.core.services.portfolio.simulator import FillSimulator
from apps.api.core.services.portfolio.manager import PortfolioManager

client = TestClient(app)

def test_cost_basis_average_cost():
    calc = CostBasisCalculator(method="AVERAGE_COST")
    
    # 1. Buy 10 @ 150
    t1 = TradeRecord(
        id="t1", order_id="o1", portfolio_id="p1", symbol="AAPL",
        asset_type=AssetType.EQUITY, side=OrderSide.BUY, quantity=10.0, price=150.0
    )
    qty, avg, pnl = calc.process_trade(t1)
    assert qty == 10.0
    assert avg == 150.0
    assert pnl == 0.0
    
    # 2. Buy 10 @ 160
    t2 = TradeRecord(
        id="t2", order_id="o2", portfolio_id="p1", symbol="AAPL",
        asset_type=AssetType.EQUITY, side=OrderSide.BUY, quantity=10.0, price=160.0
    )
    qty, avg, pnl = calc.process_trade(t2)
    assert qty == 20.0
    assert avg == 155.0
    assert pnl == 0.0
    
    # 3. Sell 10 @ 170
    t3 = TradeRecord(
        id="t3", order_id="o3", portfolio_id="p1", symbol="AAPL",
        asset_type=AssetType.EQUITY, side=OrderSide.SELL, quantity=10.0, price=170.0
    )
    qty, avg, pnl = calc.process_trade(t3)
    assert qty == 10.0
    assert avg == 155.0
    assert pnl == 150.0

def test_cost_basis_fifo():
    calc = CostBasisCalculator(method="FIFO")
    
    t1 = TradeRecord(
        id="t1", order_id="o1", portfolio_id="p1", symbol="TSLA",
        asset_type=AssetType.EQUITY, side=OrderSide.BUY, quantity=10.0, price=200.0
    )
    calc.process_trade(t1)
    
    t2 = TradeRecord(
        id="t2", order_id="o2", portfolio_id="p1", symbol="TSLA",
        asset_type=AssetType.EQUITY, side=OrderSide.BUY, quantity=20.0, price=210.0
    )
    calc.process_trade(t2)
    
    t3 = TradeRecord(
        id="t3", order_id="o3", portfolio_id="p1", symbol="TSLA",
        asset_type=AssetType.EQUITY, side=OrderSide.SELL, quantity=15.0, price=220.0
    )
    qty, avg, pnl = calc.process_trade(t3)
    assert qty == 15.0
    assert avg == 210.0
    assert pnl == 250.0

def test_order_validation():
    order = PaperOrder(
        id="o1", portfolio_id="p1", symbol="AAPL", asset_type=AssetType.EQUITY,
        side=OrderSide.BUY, type=OrderType.MARKET, quantity=10.0
    )
    res, err = validate_order(order, 1000.0, {}, 150.0)
    assert res is False
    assert "buying power" in err.lower()
    
    order.quantity = 5.0
    res, err = validate_order(order, 1000.0, {}, 150.0)
    assert res is True

def test_fill_simulator():
    sim = FillSimulator(slippage_rate=0.0, flat_commission=0.0)
    
    order = PaperOrder(
        id="o1", portfolio_id="p1", symbol="AAPL", asset_type=AssetType.EQUITY,
        side=OrderSide.BUY, type=OrderType.LIMIT, quantity=10.0, price=150.0
    )
    
    qty, price, comm = sim.simulate_fill(order, 160.0)
    assert qty == 0.0
    
    qty, price, comm = sim.simulate_fill(order, 145.0)
    assert qty > 0.0
    assert price == 150.0

def test_portfolio_manager_lifecycle():
    pm = PortfolioManager(id="p1", workspace_id="ws1", initial_cash=10000.0)
    
    order = PaperOrder(
        id="o1", portfolio_id="p1", symbol="AAPL", asset_type=AssetType.EQUITY,
        side=OrderSide.BUY, type=OrderType.MARKET, quantity=10.0
    )
    success, err = pm.execute_order(order, 150.0)
    assert success is True
    
    snap = pm.generate_snapshot()
    assert snap.cash_balance == 10000.0 - 1500.0 - 1.0
    assert snap.total_market_value == 1500.0
    assert snap.unrealized_pnl == 0.0

    pm.process_market_tick("AAPL", 160.0)
    snap = pm.generate_snapshot()
    assert snap.total_market_value == 1600.0
    assert snap.unrealized_pnl == 100.0

def test_portfolio_api_endpoints():
    res = client.get("/portfolio/snapshot?portfolio_id=default_portfolio")
    assert res.status_code == 200
    data = res.json()
    assert data["portfolio_id"] == "default_portfolio"
    assert data["cash_balance"] == 100000.0
    
    order_payload = {
        "symbol": "TSLA",
        "asset_type": "EQUITY",
        "side": "BUY",
        "type": "MARKET",
        "quantity": 5.0,
        "price": 200.0
    }
    res = client.post("/portfolio/order?portfolio_id=default_portfolio", json=order_payload)
    assert res.status_code == 200
    assert res.json()["status"] == "SUCCESS"
    
    res2 = client.get("/portfolio/snapshot?portfolio_id=default_portfolio")
    assert res2.json()["cash_balance"] < 100000.0

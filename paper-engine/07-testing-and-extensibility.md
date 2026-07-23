# Paper Trading & Exchange Simulation Engine — Testing Strategy

> Pytest order matching assertions, slippage validations, margin calls liquidations mocks, and load testing.

---

## 1. Automated Integration & Testing

The matching rules, slippage calculations, and margin requirements are tested using a regression testing suite built on pytest.

### 1.1 Limit Order Execution Test

```python
import pytest
from src.exchange.exchange_sim import ExchangeSimulator

def test_limit_order_target_tick_execution():
    """
    Given a pending BUY limit order placed at price 150.00
    When an incoming tick stream triggers a sell print at 149.90 (crossing the limit)
    Then the matching engine must execute the order and register status as 'FILLED'.
    """
    engine = ExchangeSimulator()
    
    # Register pending limit buy order
    order_id = engine.place_mock_order(
        direction="BUY",
        order_type="LIMIT",
        qty=10.0,
        limit_price=150.00
    )
    
    # Process tick stream that does not meet execution criteria
    engine.process_tick(ask_price=150.10, bid_price=150.05)
    assert engine.get_order_status(order_id) == "PENDING"
    
    # Process tick stream that matches target price
    engine.process_tick(ask_price=149.95, bid_price=149.90)
    assert engine.get_order_status(order_id) == "FILLED"
    assert engine.get_fill_price(order_id) == 149.95
```

### 1.2 Margin Call & Automatic Liquidation Test

```python
import pytest
from src.portfolio.portfolio_manager import PortfolioManager

def test_margin_utilization_ratio_automatic_liquidation():
    """
    Given an open leveraged position with a high margin requirement
    When market prices move against the position and Margin Utilization reaches 115%
    Then the engine must trigger an automated liquidation process and close the position.
    """
    manager = PortfolioManager(initial_cash=100000.0)
    
    # Setup open leveraged long position
    pos_id = manager.open_mock_position(
        symbol="NIFTY_FUT",
        direction="BUY",
        qty=100.0,
        entry_price=18000.0,
        margin_pct=10.0  # Requires 180,000 initial margin, leverage = 10x
    )
    
    # Mock price drop (losses reduce equity, increasing margin utilization)
    manager.update_market_price("NIFTY_FUT", current_price=17100.0)
    
    # Assert margin utilization exceeds call trigger (115%)
    assert manager.get_margin_utilization() >= 115.0
    
    # Trigger auto-liquidation cycle
    liquidation_events = manager.check_margin_maintenance()
    
    assert len(liquidation_events) > 0
    assert manager.get_position_status(pos_id) == "CLOSED"
    assert manager.get_margin_utilization() <= 80.0
```

---

## 2. Platform Extensibility

To integrate a new asset class or specialized fee structure (e.g. customized institutional brokerage models):
1. **Extend Fee Calculations**: Add custom fee rules inside `config/charges.json`:
   ```json
   "fee_profiles": {
     "standard_retail": {
       "brokerage": 20.00,
       "gst_pct": 18.0
     },
     "institutional_tier_1": { // Newly registered execution profile
       "brokerage_pct": 0.01,
       "gst_pct": 18.0
     }
   }
   ```
2. **Register Asset Matching rules**: Update asset parameters in order validator configuration files, mapping margins limits and expiry calendars.

# Portfolio & Position Management Engine — Testing Strategy

> Pytest incremental valuation validations, rebalancing alerts checks, and leverage threshold unit tests.

---

## 1. Automated Integration & Testing

Valuation pipelines, rebalancing detection systems, and exposure metrics calculations are validated using our pytest suite.

### 1.1 Incremental Valuation Verification

```python
import pytest
from src.valuation.valuation_pipeline import ValuationPipeline

def test_incremental_valuation_single_symbol_price_shift():
    """
    Given a portfolio containing open positions in NIFTY futures and RELIANCE stock
    When a price update event is received for RELIANCE only
    Then the engine must increment/decrement valuation of RELIANCE only, skipping NIFTY, and update NAV.
    """
    pipeline = ValuationPipeline()
    
    # Initialize mock portfolio variables
    portfolio_id = pipeline.create_mock_portfolio(
        cash=50000.0,
        positions={
            "NIFTY_FUT": {"qty": 50, "entry": 18000.0, "current": 18000.0},
            "RELIANCE": {"qty": 100, "entry": 2400.0, "current": 2400.0}
        }
    )
    
    # Verify initial NAV
    initial_nav = pipeline.get_nav(portfolio_id)
    assert initial_nav == 50000.0 + (50 * 18000.0) + (100 * 2400.0)
    
    # Process price shift event (Only RELIANCE shifts upward by 50.00)
    # The pipeline should update RELIANCE, keeping NIFTY untouched
    pipeline.process_price_update(portfolio_id, symbol="RELIANCE", new_price=2450.00)
    
    final_nav = pipeline.get_nav(portfolio_id)
    nav_difference = final_nav - initial_nav
    
    # Expected change: 100 shares * 50.00 = +5000.00
    assert nav_difference == 5000.00
```

### 1.2 Allocation Rebalancing Deviation Verification

```python
import pytest
from src.risk.allocation_engine import AllocationEngine

def test_allocation_deviation_triggers_rebalance_warnings():
    """
    Given targeted weights allocations for stocks and cash
    When position price appreciation pushes stocks weight beyond target threshold limit
    Then the engine must detect the deviation and trigger a rebalancing alert.
    """
    engine = AllocationEngine()
    
    # Register targeted model allocations (Stock target 80%, cash target 20%)
    targets = {"STOCKS": 0.80, "CASH": 0.20}
    threshold = 0.05  # Trigger alert on 5% deviation
    
    # Current portfolio allocation: Stocks value has shifted to 86%, Cash to 14%
    current_allocations = {"STOCKS": 0.86, "CASH": 0.14}
    
    alerts = engine.check_deviation_drift(current_allocations, targets, threshold)
    
    assert len(alerts) == 1
    assert alerts[0]["asset_class"] == "STOCKS"
    assert alerts[0]["deviation"] == pytest.approx(0.06)
    assert alerts[0]["rebalance_direction"] == "SELL"
```

---

## 2. Platform Extensibility

To register a new asset category or customized rebalancing rule:
1. **Extend Allocation Weights**: Map the asset constraints in `config/rebalancing_rules.json` to register default target buckets.
2. **Add Customized Verification Checks**: Extend `check_deviation_drift` inside `allocation_engine.py` to support specific constraints (e.g. currency exposure, sector limits, macro regime rules).

# Options & Derivatives Intelligence Platform — Testing Strategy

> Pytest Black-Scholes Greeks validations, Max Pain optimization calculations tests, and future asset extensions adapters.

---

## 1. Automated Integration & Testing

The Black-Scholes calculations, Max Pain optimization routines, and PCR updates are validated using our pytest suite.

### 1.1 Black-Scholes Greeks Validation

```python
import pytest
import math
from src.engines.greeks import GreeksEngine

def test_black_scholes_delta_valuation():
    """
    Given an underlying price S=100, strike price K=100, time to expiry T=1 (year),
    implied volatility sigma=0.2 (20%), and risk-free rate r=0.05 (5%)
    When calculating Call Delta
    Then the result must match the mathematically derived value (~0.6368).
    """
    engine = GreeksEngine()
    
    # Run calculation
    delta_call = engine.calculate_delta(
        option_type="CALL",
        underlying_price=100.0,
        strike_price=100.0,
        time_to_expiry_years=1.0,
        implied_volatility=0.2,
        risk_free_rate=0.05
    )
    
    # Theoretical value:
    # d1 = (ln(100/100) + (0.05 + 0.2^2 / 2) * 1) / (0.2 * sqrt(1))
    # d1 = (0 + 0.07) / 0.2 = 0.35
    # N(0.35) = ~0.6368
    assert delta_call == pytest.approx(0.63683, abs=1e-4)
```

### 1.2 Max Pain Strike Verification

```python
import pytest
from src.engines.max_pain import MaxPainEngine

def test_max_pain_strike_calculation():
    """
    Given a mock option chain with symmetric Open Interest around strike 18000
    When calculating overall buyer loss
    Then the Max Pain strike must resolve to 18000.
    """
    engine = MaxPainEngine()
    
    # Symmetric option chain data around strike 18000
    mock_option_chain = [
        {"strike": 17800, "call_oi": 1000, "put_oi": 5000},
        {"strike": 17900, "call_oi": 2000, "put_oi": 4000},
        {"strike": 18000, "call_oi": 8000, "put_oi": 8000}, # Highest liquidity concentration
        {"strike": 18100, "call_oi": 4000, "put_oi": 2000},
        {"strike": 18200, "call_oi": 5000, "put_oi": 1000}
    ]
    
    max_pain_strike = engine.find_max_pain(mock_option_chain)
    
    # Minimum loss point must be 18000
    assert max_pain_strike == 18000
```

---

## 2. Platform Extensibility

To extend calculations to a new asset class or exchange:
1. **Extend Subscription Hooks**: Map data ingestion fields within `src/queue/subscriber.py` to match the target feeds format.
2. **Implement Pricing Models**: Inherit from `BasePricingEngine` in `src/engines/greeks.py` to support customized model formulations (e.g. binomial models for MCX options).

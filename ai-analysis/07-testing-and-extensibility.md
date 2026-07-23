# AI Technical Analysis Engine — Testing & Extensibility

> Comprehensive verification parameters, test assertions, and integration specifications for future scalability.

---

## 1. Unit Testing Specifications

To ensure mathematical accuracy across indicator updates and analyzer logic, the system relies on a regression testing suite built on pytest.

### 1.1 Test Scenario Assertions

```python
import pytest
import pandas as pd
import numpy as np
from src.analyzers.trend_analyzer import TrendAnalyzer
from src.analyzers.structure_analyzer import StructureAnalyzer

def test_trend_analyzer_bullish_classification():
    """
    Given a synthetic price series trending upwards (Price > EMA20 > EMA50 > EMA200)
    When evaluated by the TrendAnalyzer
    Then the trend_state must equal 'BULLISH' and confidence_pct must be >= 80%
    """
    prices = np.linspace(100.0, 150.0, 300)
    df = pd.DataFrame({
        "open": prices, "high": prices + 1, "low": prices - 1, "close": prices, "volume": 1000
    })
    # Add calculated moving averages
    df["ema_20"] = df["close"].ewm(span=20).mean()
    df["ema_50"] = df["close"].ewm(span=50).mean()
    df["ema_200"] = df["close"].ewm(span=200).mean()
    df["adx"] = 35.0  # Mock strong trend strength
    
    analyzer = TrendAnalyzer()
    result = analyzer.analyze(df)
    
    assert result["trend_state"] == "BULLISH"
    assert result["trend_strength"] == "STRONG"
    assert result["confidence_pct"] >= 80.0

def test_structure_analyzer_bos_breakout():
    """
    Given a synthetic series with a swing high at 120.0 followed by a price break to 121.0
    When evaluated by the StructureAnalyzer
    Then a bullish Break of Structure (BoS) event must be flagged.
    """
    # Create fake price series representing: swing high, retracement, breakout
    prices = [118, 119, 120, 119, 118, 119, 121]
    df = pd.DataFrame({
        "open": prices, "high": prices, "low": prices, "close": prices, "volume": 1000
    })
    
    analyzer = StructureAnalyzer()
    result = analyzer.analyze(df)
    
    # Assert BoS parameters
    assert "BOS_BULLISH" in result["last_break_type"]
    assert result["swing_high"] == 120.0
```

---

## 2. Dynamic Analyzer Extensibility

To install a new analyzer (e.g. `OrderFlowAnalyzer` checking raw order book bid-asks):
1. **Inherit Base Class**: Create a module implementing the `BaseAnalyzer` contract.
2. **Register Plugin**: Append the class instance to the `AnalysisWorker` initialization configuration map:
   ```python
   # inside src/app.py
   self.worker.register_analyzer("order_flow", OrderFlowAnalyzer())
   ```
3. **Update Aggregator Weights**: Allocate weight metrics inside the `EvidenceAggregator` settings:
   ```json
   // inside config/settings.json
   "aggregation_weights": {
     "trend": 0.20,
     "momentum": 0.15,
     "structure": 0.25,
     "sr_zones": 0.15,
     "volume": 0.10,
     "order_flow": 0.15  // Allocated weight without modifying execution core
   }
   ```

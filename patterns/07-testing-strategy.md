# Pattern Recognition Engine — Testing Strategy

> Diagnostic verification bounds, pytest assertion modules, and parallel performance testing checks.

---

## 1. Automated Unit Testing

The validation of pattern scanners relies on a regression testing suite built on pytest.

### 1.1 Doji Candlestick Classifier Scenarios

```python
import pytest
import pandas as pd
from src.detectors.candlestick_detector import CandlestickDetector

def test_doji_candlestick_validation():
    """
    Given a candle where open and close prices are identical (Open=100.0, Close=100.0)
    When evaluated by the CandlestickDetector
    Then a DOJI pattern must be identified.
    """
    # Create single-row DataFrame
    df = pd.DataFrame({
        "open": [100.0],
        "high": [105.0],
        "low": [95.0],
        "close": [100.0],
        "volume": [1200]
    })
    detector = CandlestickDetector()
    result = detector.scan_doji(df)
    
    assert len(result) == 1
    assert result[0]["pattern"] == "doji"
    assert result[0]["confidence"] == 100.0
```

### 1.2 Double Bottom Pattern Verification Setup

```python
import numpy as np
from src.detectors.chart_pattern_detector import ChartPatternDetector

def test_double_bottom_validation():
    """
    Given a synthetic price series matching a Double Bottom (Valley 1, Peak, Valley 2, Breakout)
    When evaluated by the ChartPatternDetector
    Then a DOUBLE_BOTTOM pattern must be identified.
    """
    # Create price path: 100 -> 90 (first bottom) -> 95 (neckline) -> 90 (second bottom) -> 98 (breakout)
    prices = [100, 98, 96, 94, 92, 90, 91, 93, 95, 94, 92, 90.05, 91, 93, 95, 98]
    df = pd.DataFrame({
        "open": prices, "high": prices, "low": prices, "close": prices, "volume": 1000
    })
    # Add fake swing points
    df["pivot_high"] = np.nan
    df["pivot_low"] = np.nan
    # Set swing pivots at indices
    df.loc[5, "pivot_low"] = 90.0
    df.loc[8, "pivot_high"] = 95.0
    df.loc[11, "pivot_low"] = 90.05
    
    detector = ChartPatternDetector()
    result = detector.detect_double_bottom(df)
    
    assert len(result) == 1
    assert result[0]["pattern"] == "double_bottom"
    assert result[0]["neckline_price"] == 95.0
```

---

## 2. High-Throughput Load Verification

- **Data Stress Verification**: A load test script pipes synthetic timeseries streams (2,000 tick updates per second) representing 5,000 active tickers through the scanner queue.
- **Assertions**:
  - Processor memory consumption stays constant over a 12-hour continuous test window (checking for memory leaks in Pandas loops).
  - High-priority breakouts compute under 25 milliseconds, and normal candlestick loops resolve under 120 milliseconds.

# Performance Analytics & Research Dashboard — Testing Strategy

> Pytest mock attribution asserts, CSV export builders tests, and future workspaces adapters guides.

---

## 1. Automated Integration & Testing

The aggregation engines, dataset formatters, and attribution calculations are validated using our pytest suite.

### 1.1 Performance Attribution Verification

```python
import pytest
from src.attribution.attribution_engine import AttributionEngine

def test_performance_regime_attribution_calculations():
    """
    Given a list of trades associated with different market regimes
    When evaluated by the AttributionEngine
    Then the calculated regime attribution percentages must sum to 100% of realized returns.
    """
    engine = AttributionEngine()
    
    # Mock trade logs
    mock_trades = [
        {"pnl": 500.0, "regime": "BULL_TREND"},
        {"pnl": 300.0, "regime": "BULL_TREND"},
        {"pnl": -200.0, "regime": "VOLATILE_RANGE"},
        {"pnl": -100.0, "regime": "BEAR_TREND"}
    ]
    
    # Total portfolio profit: 500 + 300 - 200 - 100 = 500.00
    attributions = engine.calculate_regime_attribution(mock_trades)
    
    # Expected distributions:
    # BULL_TREND: 800 / 500 = 1.6 (160%)
    # VOLATILE_RANGE: -200 / 500 = -0.4 (-40%)
    # BEAR_TREND: -100 / 500 = -0.2 (-20%)
    # Sum: 1.6 - 0.4 - 0.2 = 1.0 (100%)
    assert attributions["BULL_TREND"] == pytest.approx(1.6)
    assert attributions["VOLATILE_RANGE"] == pytest.approx(-0.4)
    assert attributions["BEAR_TREND"] == pytest.approx(-0.2)
```

### 1.2 CSV Export Generator Verification

```python
import pytest
from src.reporting.exporters import ExportEngine

def test_csv_exporter_column_formatting():
    """
    Given a list of trade dictionaries
    When formatted by the ExportEngine as a CSV file
    Then the header row must match the configured structure.
    """
    exporter = ExportEngine()
    
    mock_trades = [
        {"trade_id": "tr_01", "symbol": "RELIANCE", "direction": "BUY", "pnl": 150.0}
    ]
    
    csv_bytes = exporter.export_to_csv(mock_trades)
    csv_string = csv_bytes.decode("utf-8")
    
    # Parse header row
    header = csv_string.splitlines()[0]
    expected_header = "trade_id,symbol,direction,pnl"
    
    assert header == expected_header
```

---

## 2. Platform Extensibility

To register a new custom dashboard widget type or custom export format:
1. **Extend BaseWidget class**: Add the layout schema in `config/dashboard_layouts.json`.
2. **Implement Formatting Interfaces**: Inherit from `BaseExporter` in `src/reporting/exporters.py` to add new output formats (e.g. customized XML/PDF).

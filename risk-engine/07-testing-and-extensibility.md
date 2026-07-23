# Risk Management & Risk Analytics Engine — Testing Strategy

> Pytest risk scoring assertions, concentration alerts tests, and future adapters registration guidelines.

---

## 1. Automated Integration & Testing

The aggregation engines, normalized indicators, and stress test calculations are validated using our pytest suite.

### 1.1 Risk Scoring Formula Verification

```python
import pytest
from src.scoring.scoring_engine import RiskScoringEngine

def test_risk_scoring_matrix_weighted_aggregation():
    """
    Given normalized indicator scores for multiple risk dimensions
    When processed by the RiskScoringEngine
    Then the calculated overall risk score must match the weighted sum of inputs.
    """
    engine = RiskScoringEngine()
    
    # Configure mock weight profiles
    engine.weights = {
        "portfolio_risk": 0.30,
        "margin_risk": 0.30,
        "exposure_risk": 0.40
    }
    
    # Raw normalized indicators compiled by the aggregator
    mock_normalized_scores = {
        "portfolio_risk": 0.50,
        "margin_risk": 0.80,
        "exposure_risk": 0.60
    }
    
    overall_score = engine.calculate_overall_score(mock_normalized_scores)
    
    # Expected weighted sum calculation:
    # (0.30 * 0.50) + (0.30 * 0.80) + (0.40 * 0.60)
    # = 0.15 + 0.24 + 0.24 = 0.63
    expected_score = 0.63
    
    assert overall_score == pytest.approx(expected_score)
```

### 1.2 Exposure Concentration Warning Verification

```python
import pytest
from src.analyzers.exposure import ExposureAnalyzer

def test_concentration_score_triggers_warnings():
    """
    Given a portfolio containing highly concentrated asset allocations
    When evaluated by the ExposureAnalyzer
    Then the concentration score (HHI) must trigger a concentration alert.
    """
    analyzer = ExposureAnalyzer()
    
    # Setup highly concentrated portfolio allocations (Stocks value at 65%, Option value at 35%)
    mock_weights = [0.65, 0.35]
    
    hhi_score = analyzer.calculate_hhi_concentration(mock_weights)
    
    # Expected HHI: 0.65^2 + 0.35^2 = 0.4225 + 0.1225 = 0.545
    assert hhi_score == pytest.approx(0.545)
    
    # Verify concentration warning flag is activated (threshold is CS >= 0.22)
    warning_flag = analyzer.evaluate_concentration_status(hhi_score)
    assert warning_flag == "CRITICAL"
```

---

## 2. Platform Extensibility

To register a new risk analyzer plugin (e.g. customized execution slippage monitors or macroeconomic event alerts):
1. **Extend Base Analyzer Interface**: Create a class conforming to the standard analyzer contract.
2. **Add Weight Allocation**: Register the new analyzer weight in `config/risk_weights.json`:
   ```json
   "weights": {
     "portfolio_risk": 0.20,
     "margin_risk": 0.20,
     "exposure_risk": 0.15,
     "position_risk": 0.15,
     "volatility_risk": 0.10,
     "liquidity_risk": 0.10,
     "macro_event_risk": 0.10 // Newly registered risk dimension
   }
   ```
3. **Handle Normalization Output**: Implement a corresponding normalization function inside `RiskEvidenceAggregator` to ensure values are mapped onto the standard `[0.0, 1.0]` scale.

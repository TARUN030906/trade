# Market Regime Detection Engine — Testing Strategy

> pytest testing validation suites, transition mock evaluations, and concurrency load tests.

---

## 1. Automated Integration & Testing

The environment classifiers and state transition logic are tested using regression tests built on pytest.

### 1.1 Trend-to-Range Transition Detection Test

```python
import pytest
from src.transition.transition_detector import TransitionDetector

def test_trend_to_range_regime_transition():
    """
    Given an active trend state and a series of incoming environment vectors showing declining ADX and trend stability
    When evaluated by the TransitionDetector
    Then the engine must detect a 'TREND_TO_RANGE' transition and assign a high transition confidence score.
    """
    detector = TransitionDetector()
    
    # Set initial state
    detector.force_state("STRONG_BULL_TREND")
    
    # Mock aggregated context showing trend exhaustion
    mock_context_decay = {
        "trend": {
            "adx": 18.2,            # Below trend threshold of 20.0
            "stability_r2": 0.15,   # Low trend regression coefficient
            "slope": -0.01          # Flattened slope
        },
        "volatility": {
            "relative_vol": 0.85    # Flat volatility
        },
        "liquidity": {
            "spread_bps": 1.2
        }
    }
    
    # Process the new context
    transition_event = detector.evaluate_transition(mock_context_decay)
    
    assert transition_event.is_detected is True
    assert transition_event.target_state == "MEAN_REVERSION_RANGE"
    assert transition_event.transition_code == "TREND_TO_RANGE"
    assert transition_event.confidence >= 75.0
```

### 1.2 Transition Confidence Formula Assertions

```python
def test_transition_confidence_calculations():
    """
    Given a volatility squeeze breakout scenario
    When calculating Transition Confidence
    Then the calculated confidence score must exceed 80%.
    """
    detector = TransitionDetector()
    
    # Parameters for a breakout on heavy volume
    vol_expansion = 90.0
    breakout_momentum = 85.0
    order_book_imbalance = 80.0
    
    score = detector.calculate_transition_confidence(
        vol_exp=vol_expansion,
        mom=breakout_momentum,
        imbalance=order_book_imbalance
    )
    
    # Assert weight: (0.40 * 90) + (0.35 * 85) + (0.25 * 80) = 36 + 29.75 + 20 = 85.75
    assert score == pytest.approx(85.75)
    assert score >= 80.0
```

---

## 2. Load & Concurrency Stress Verification

- **Throughput Test**: Streams tick data and historical OHLC series for 2,500 mock instruments simultaneously into the queue.
- **Latency Benchmark**:
  - Processing time for all 6 environmental calculations and transition reviews must remain under 50ms at the 99th percentile.
  - Memory consumption must not exceed 2.0 GB RSS under full load.

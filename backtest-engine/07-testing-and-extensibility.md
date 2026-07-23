# Historical Backtesting & Simulation Platform — Testing Strategy

> Pytest chronological replay loops validations, mock walk-forward partitions checks, and extensibility plugin paths.

---

## 1. Automated Integration & Testing

The chronological ordering, time locks, and walk-forward date generators are validated using our pytest suite.

### 1.1 Chronological Sequencing Verification

```python
import pytest
from src.replay.time_controller import TimeController

def test_chronological_sequence_future_leak_prevention():
    """
    Given a list of market events (ticks, economic news, sentiment) sorted by time
    When historical replay processes steps
    Then the TimeController must process events in strict chronological order, blocking future events.
    """
    controller = TimeController(start_time="2026-07-18T10:00:00Z")
    
    # Configure mock chronological database events
    mock_events = [
      {"time": "2026-07-18T10:00:01Z", "type": "TICK", "symbol": "RELIANCE", "price": 2400.0},
      {"time": "2026-07-18T10:00:02Z", "type": "NEWS", "hl": "Economic Index Released"},
      {"time": "2026-07-18T09:59:58Z", "type": "TICK", "symbol": "NIFTY", "price": 18000.0} # Out of order event
    ]
    
    # Load and sort events chronologically
    sorted_events = controller.prime_timeline(mock_events)
    
    # Assert formatting sort orders
    assert sorted_events[0]["time"] == "2026-07-18T09:59:58Z"
    assert sorted_events[2]["time"] == "2026-07-18T10:00:02Z"
    
    # Set clock to T1 (10:00:01Z)
    controller.advance_to("2026-07-18T10:00:01Z")
    
    # Assert future events (T10:00:02Z) cannot be read by strategies
    assert controller.is_visible(sorted_events[2]["time"]) is False
    assert controller.is_visible(sorted_events[0]["time"]) is True
```

### 1.2 Walk-Forward Split Partition Verification

```python
import pytest
from src.controller import WalkForwardPlanner

def test_walk_forward_expanding_window_generation():
    """
    Given historical range limits from Jan 2025 to Dec 2025
    When generating expanding window partition ranges
    Then the splits must match training-to-validation boundaries.
    """
    planner = WalkForwardPlanner()
    
    splits = planner.generate_expanding_splits(
        start_date="2025-01-01",
        end_date="2025-05-01",
        initial_train_months=2,
        val_months=1
    )
    
    # Expected Splits:
    # Split 1: Train (Jan, Feb), Val (Mar)
    # Split 2: Train (Jan, Feb, Mar), Val (Apr)
    assert len(splits) == 2
    assert splits[0]["train_end"] == "2025-02-28"
    assert splits[0]["val_end"] == "2025-03-31"
    assert splits[1]["train_end"] == "2025-03-31"
    assert splits[1]["val_end"] == "2025-04-30"
```

---

## 2. Platform Extensibility

To integrate a new strategy indicator or custom machine learning model:
1. **Extend Strategy Adapter Class**: Register inside `src/strategy/runner.py` by conforming to standard event callback interfaces.
2. **Expose Result Serialization Logic**: Register output configurations inside database queries schemas, saving metrics to the postgres logs tables.

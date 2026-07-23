# Market Screener & Intelligent Alert Platform — Testing Strategy

> Pytest alert deduplication unit tests, Alert Quality Score (AQS) calculations validation, and custom condition registration hooks.

---

## 1. Automated Integration & Testing

The deduplication state machines, rate-limiting filters, and Alert Quality Scorer (AQS) are validated using our pytest suite.

### 1.1 Alert Deduplication Verification

```python
import pytest
import time
from src.notifications.deduplicator import AlertsDeduplicator

def test_alert_deduplication_cooldown_lock():
    """
    Given an alert that has just been triggered and sent to the user
    When the same alert is triggered again within its cooldown window (e.g. 5 seconds later)
    Then the Deduplicator must block the duplicate alert and return False.
    """
    deduplicator = AlertsDeduplicator()
    
    # Configure mock alert payload
    alert_payload = {
        "symbol": "RELIANCE",
        "alert_type": "PRICE_BREAKOUT",
        "timeframe": "15m"
    }
    
    # First trigger: should pass and set the cooldown lock
    first_trigger = deduplicator.process_alert(alert_payload, cooldown_seconds=60)
    assert first_trigger is True
    
    # Second trigger (immediate): should be blocked by the active cooldown lock
    second_trigger = deduplicator.process_alert(alert_payload, cooldown_seconds=60)
    assert second_trigger is False
```

### 1.2 Alert Quality Score Verification

```python
import pytest
from src.decision.quality_scorer import AlertQualityScorer

def test_alert_quality_score_compilation():
    """
    Given a raw alert with high volume confirmation and matching regime alignment
    When evaluated by the AlertQualityScorer
    Then the computed score must reflect the combined signal strength.
    """
    scorer = AlertQualityScorer()
    
    # Inputs: base=0.8, regime=1.0 (matching), volume=0.8 (multiplier), pattern=0.0, news=0.0
    # Weights: base=0.2, regime=0.2, volume=0.2, pattern=0.2, news=0.2 (equal weights)
    score = scorer.calculate_aqs(
        base_confidence=0.8,
        regime_alignment=1.0,
        volume_confirm=0.8,
        pattern_confirm=0.0,
        news_sentiment=0.0
    )
    
    # Expected: (0.8*0.2) + (1.0*0.2) + (0.8*0.2) + (0*0.2) + (0*0.2)
    # Expected: 0.16 + 0.20 + 0.16 + 0.0 + 0.0 = 0.52
    assert score == pytest.approx(0.52)
```

---

## 2. Platform Extensibility

To register a new custom screening condition or alert delivery channel:
1. **Extend BaseScanner class**: Inherit from `BaseScanner` in `src/screening/scanner.py` to create a custom scanner block.
2. **Implement Channel Interface**: Inherit from `BaseNotificationChannel` in `src/notifications/notification_manager.py` to support new delivery channels (e.g. customized SMS/Slack integrations).

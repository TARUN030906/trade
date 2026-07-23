# AI Decision Support Engine — Testing Strategy

> Unit testing pytest assertions, conflict checking mocks, and performance stress evaluations.

---

## 1. Automated Unit Testing

Core logic is verified using Python unit testing blocks built on pytest.

### 1.1 Trend Exhaustion Conflict Scenario Test

```python
import pytest
from datetime import datetime, timedelta
from src.core.conflict_resolver import ConflictResolver
from src.models.evidence import EvidencePacket

def test_trend_divergence_conflict_resolution():
    """
    Given a bullish trend evidence packet and a bearish momentum divergence evidence packet
    When processed by the ConflictResolver
    Then the conflict must be identified as 'EXHAUST' and the trend weight scaled down by 50%.
    """
    now = datetime.utcnow()
    
    # 1. Bullish Trend Evidence
    trend_ev = EvidencePacket(
        evidence_id="ev_trend_123",
        evidence_type="BULLISH_TREND",
        source_module="technical_analysis",
        timestamp=now,
        instrument="NIFTY",
        timeframe="15m",
        weight=0.6,
        confidence=85.0,
        reliability_score=75.0,
        expiry=now + timedelta(minutes=15),
        explanation="EMA 20 > EMA 50 > EMA 200"
    )
    
    # 2. Bearish Momentum Divergence Evidence
    div_ev = EvidencePacket(
        evidence_id="ev_div_124",
        evidence_type="BEARISH_DIVERGENCE",
        source_module="patterns",
        timestamp=now,
        instrument="NIFTY",
        timeframe="15m",
        weight=0.4,
        confidence=80.0,
        reliability_score=70.0,
        expiry=now + timedelta(minutes=15),
        explanation="Price making higher high but RSI recording lower high"
    )
    
    resolver = ConflictResolver()
    resolved_evidence, active_conflicts = resolver.resolve([trend_ev, div_ev])
    
    # Assert conflict detection and weight updates
    assert len(active_conflicts) == 1
    assert active_conflicts[0].code == "EXHAUST"
    
    # Assert trend evidence weight is decreased
    updated_trend = next(e for e in resolved_evidence if e.evidence_type == "BULLISH_TREND")
    assert updated_trend.weight == pytest.approx(0.3)  # 0.6 * 0.5
```

### 1.2 Confidence Engine Score Calculation Test

```python
from src.core.confidence_engine import ConfidenceEngine

def test_confidence_calculations():
    """
    Given complete and stable signal streams with high reliability ratings
    When evaluated by the ConfidenceEngine
    Then the generated Confidence Score must exceed 80.0.
    """
    engine = ConfidenceEngine()
    
    # Test data representation
    evidence_quality = 90.0
    market_clarity = 95.0
    signal_stability = 90.0
    data_completeness = 100.0
    
    score = engine.calculate_confidence(
        q_evidence=evidence_quality,
        m_clarity=market_clarity,
        s_stability=signal_stability,
        d_completeness=data_completeness
    )
    
    assert score == pytest.approx(93.0)  # (0.3*90) + (0.3*95) + (0.25*90) + (0.15*100)
    assert score >= 80.0
```

---

## 2. Load & Performance Verification

- **Inference Latency Stress Suite**: Pipeline test that streams 10,000 mock evidence records per minute into the queue.
- **Latency Benchmarks**:
  - 95th Percentile: Aggregation, conflict resolution, and confidence calculations resolve under 30 milliseconds.
  - Memory footprints remain stable under 1.5 GB RSS for 24 hours of continuous operations.

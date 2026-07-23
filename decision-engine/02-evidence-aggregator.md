# AI Decision Support Engine — Evidence Aggregation

> Ingestion pipelines, unified data models, and timestamp sequence alignment.

---

## 1. Unified Evidence Schema

For the system to process incoming observations uniformly, every upstream module (Technical Analysis, Pattern Scanners, Order Book Liquidity) must format its results to match a strictly typed **Evidence Payload Schema**.

### 1.1 Python Dataclass Interface definition

```python
from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class EvidencePacket(BaseModel):
    """
    Standardized payload for all incoming intelligence points.
    """
    evidence_id: str = Field(..., description="Unique UUID for this analysis event")
    evidence_type: str = Field(..., description="E.g., MA_CROSSOVER, BREAKOUT, OB_LIQUIDITY")
    source_module: str = Field(..., description="Module source, e.g., technical_analysis, patterns")
    timestamp: datetime = Field(..., description="UTC timestamp of the detection")
    instrument: str = Field(..., description="E.g., NIFTY, Crude Oil")
    timeframe: str = Field(..., description="E.g., 5m, 1h, Daily")
    weight: float = Field(..., description="Preassigned system weight of this evidence (0.0 to 1.0)")
    confidence: float = Field(..., description="Module confidence rating (0.0 to 100.0)")
    supporting_metrics: Dict[str, Any] = Field(default_factory=dict, description="Custom indicator metrics")
    reliability_score: float = Field(..., description="Historical success rate of this specific indicator (0.0 to 100.0)")
    expiry: datetime = Field(..., description="UTC expiration timestamp under which this evidence remains active")
    explanation: str = Field(..., description="Human-readable summary message")
```

---

## 2. Ingestion & Aggregation Pipeline

The `EvidenceAggregator` runs as an asynchronous dispatcher pipeline.

```
       [ Raw Evidence Message Bus ]
                    │
                    ▼
     [ Deduplicator & Cleanup Filter ]
                    │ (Removes expired & duplicate IDs)
                    ▼
       [ Grouping & Sorting Buffer ]
                    │ (Groups by Symbol + Timeframe)
                    ▼
     ┌───────────────────────────────┐
     │  Time-Aligned Aggregation     │
     │  - Combines matching windows  │
     │  - Identifies intersections   │
     └──────────────┬────────────────┘
                    │
                    ▼
      Resolved Aggregated Candidates
```

### Aggregation Stages
1. **Deduplication**: Filters out packets matching previously processed `evidence_id` fields within the last 1 minute to prevent network rebroadcasts.
2. **Buffer Sorting**: Pins incoming packets into temporary Redis-backed queues segmented by symbol: `queue:evidence:{symbol}`.
3. **Temporal Alignment**: Combines evidence packets whose timestamps fall within the same candlestick boundary. For a 5-minute timeframe, any observations detected within the same 5-minute candle block are paired for evaluation.
4. **Pruning (Garbage Collection)**: A worker drops packets whose timestamps exceed the configured `expiry` time.

# Market Regime Detection Engine — Confidence & Caching

> Confidence scoring mathematical models, Redis DB 6 memory layouts, and key eviction policies.

---

## 1. Multi-Dimensional Confidence Engine

Rather than displaying a static regime classification, the system computes a dynamic **Regime Confidence** score ($RC_{score}$) out of 100:

$$RC_{score} = \text{Norm}\left( 0.35 \cdot S_{stability} + 0.35 \cdot S_{similarity} + 0.30 \cdot D_{completeness} \right)$$

### 1.1 Stability Score ($S_{stability}$)
Measures how long the market has maintained the current regime without erratic flipping:

$$S_{stability} = 100 \times \left(1.0 - \frac{\text{Transitions in last 50 bars}}{50}\right)$$

- *High regime volatility (rapid transitions) penalizes confidence, expressing chop.*

### 1.2 Historical Similarity ($S_{similarity}$)
Measures the similarity of the current environment to historical regimes of the same class:

$$S_{similarity} = \text{CosineSimilarity}(\vec{V}_{current}, \vec{V}_{historical})$$

- *Calculated against active historical centroid records in PostgreSQL.*

### 1.3 Data Completeness ($D_{completeness}$)
Ensures all required environments are reporting:

$$D_{completeness} = \left(\frac{\text{Reporting Environment Count}}{\text{Total Configured (6)}}\right) \times 100$$

---

## 2. In-Memory Active Cache Layout (Redis DB 6)

To support sub-50ms execution loops, the engine caches active regimes in **Redis DB 6 (Regime State Caching)**.

```
       [ Client Request / Internal Check ]
                       │
                       ▼
         [ Look up cache: Redis DB 6 ]
     - key: `regime:active:{symbol}:{timeframe}`
                       ├─► Hit ──► Return current regime state
                       └─► Miss ─► Fallback to DB query + Compute
```

- **Key Schema**: `regime:active:{symbol}:{timeframe}`
- **Storage Type**: Redis Hash (`HSET`) mapping:
  - `current_regime`: e.g. `STRONG_BULL_TREND`
  - `confidence`: e.g. `85.4`
  - `transition_status`: e.g. `STABLE`
  - `last_calculated`: e.g. `2026-07-18T10:55:00Z`
- **TTL Cache Policies**:
  - Intraday timeframes (1m to 30m): TTL 2 Hours.
  - Hourly / Daily: TTL 24 Hours.
  - Weekly / Monthly: TTL 30 Days.
- **Locking Mechanism**: Utilizes Redis redlock controls when writing transition state signals to prevent dual-write corruption between workers.

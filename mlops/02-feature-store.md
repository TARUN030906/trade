# MLOps & Model Lifecycle Platform — Feature Store

> Online/Offline Feature Store synchronization, feature versioning, and TimescaleDB/Redis storage.

---

## 1. Feature Store Architecture

The **Feature Store** provides a centralized repository for caching and serving versioned features. It is split into two layers: the **Offline Feature Store** for historical backtesting and training, and the **Online Feature Store** for low-latency live inference.

```
                  [ Real-Time Data Ingest / Timeseries ]
                                    │
       ┌────────────────────────────┴────────────────────────────┐
       ▼ (Micro-batch writing)                                   ▼ (Incremental updates)
┌─────────────────────────────────┐                       ┌─────────────────────────────────┐
│     Offline Feature Store       │                       │      Online Feature Store       │
│      (TimescaleDB Engine)       │                       │        (Redis DB 2 Engine)      │
│  - Deep historical backtests   │                       │  - Low latency inference (<5ms) │
│  - Versioned training data sets │                       │  - Key-value feature metrics    │
└─────────────────────────────────┘                       └─────────────────────────────────┘
```

---

## 2. Feature Schema & Versioning

To prevent data leakage during training, features are versioned and queryable by a unique **Feature Set ID** linked to exact timestamps.

### Feature Meta Registry Schema
```json
{
  "feature_group": "technical_indicators",
  "version": "v1.2.0",
  "features": [
    { "name": "rsi_14", "type": "FLOAT", "description": "14-period Relative Strength Index" },
    { "name": "ema_200_diff", "type": "FLOAT", "description": "Percentage distance from 200 EMA" }
  ],
  "update_frequency": "1m",
  "online_ttl_seconds": 3600
}
```

---

## 3. Online/Offline Storage Mapping

### 3.1 Online Store (Redis DB 2)
Stores only the latest active feature values required for live predictions.
- **Key Schema**: `feature:online:{symbol}:{feature_group}`
- **Storage Type**: Redis Hash (`HSET`)
  - `rsi_14`: `58.24`
  - `ema_200_diff`: `1.04`
  - `last_updated`: `2026-07-18T10:30:00Z`
- **TTL**: 1 Hour (auto-evicted if a data feed ceases).

### 3.2 Offline Store (TimescaleDB)
Stores the complete historical feature ledger. It utilizes TimescaleDB's hypertable structure partitioned by time to run fast queries across multi-gigabyte datasets:

```sql
CREATE TABLE offline_features (
    timestamp TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(16) NOT NULL,
    feature_group VARCHAR(32) NOT NULL,
    features JSONB NOT NULL,
    version VARCHAR(16) NOT NULL
);

-- Convert to hypertable
SELECT create_hypertable('offline_features', 'timestamp');
CREATE INDEX idx_offline_features_lookup ON offline_features (symbol, feature_group, timestamp DESC);
```

This dual-tier layout ensures that training reads from consistent historical schemas, while inference reads from an in-memory Redis cache in `<5`ms.

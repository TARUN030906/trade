# Pattern Recognition Engine — Integration & Telemetry

> Real-time data caching models, metric dashboards, and sequence communication flows.

---

## 1. Engine Event Pipeline Flow

Visualizes the lifecycle of a detected pattern from the WebSocket source up to downstream consumers.

```mermaid
sequenceDiagram
    participant Ingest as Timeframe Aggregator
    participant Queue as SCANNER_QUEUE
    participant Scanners as Scanning Daemons
    participant Val as ValidationEngine
    participant Stats as Historical Stats Engine
    participant Broadcast as Redis Pub/Sub
    
    Ingest->>Queue: Push Closed 5m Bar (symbol: NIFTY)
    activate Queue
    Queue->>Scanners: Concurrently Scan Candlestick, Chart, Breakout, Structure
    activate Scanners
    Scanners->>Scanners: Run shape matching math
    Scanners->>Val: Emit candidate pattern: Bullish Hammer
    deactivate Scanners
    
    activate Val
    Val->>Val: Verify volume context & trend alignment
    alt Pattern Valid
        Val->>Stats: Route checked object
        deactivate Val
        activate Stats
        Stats->>Stats: Fetch historical accuracy from cache
        Stats->>Broadcast: Broadcast scored Pattern Intelligence JSON
        deactivate Stats
        activate Broadcast
        Note over Broadcast: Channel: patterns:NIFTY:5m
        Broadcast-->>Broadcast: Route to Chart Overlays, Alerts, and Decision Engine
        deactivate Broadcast
    end
    deactivate Queue
```

---

## 2. In-Memory Ingest Cache (Redis DB 3)

Scanning multi-candle chart formations requires instant access to lists of historical bars. The engine maintains historical bar caches in **Redis DB 3 (Time-Series Cache)**:

- **Key Schema**: `pattern:cache:{symbol}:{timeframe}`
- **Storage Type**: Redis List (`RPUSH` + `LTRIM`).
- **Pruning Policy**: Caches are capped at a maximum length of 300 bars. Newly closed bars are pushed to the tail, and the oldest bar is evicted:
  ```python
  # Non-blocking rolling array cache update
  pipe = redis.pipeline()
  pipe.rpush("pattern:cache:NIFTY:5m", serialized_bar)
  pipe.ltrim("pattern:cache:NIFTY:5m", -300, -1)
  pipe.execute()
  ```

---

## 3. Monitoring Indicators & Prometheus Telemetry

Exposes operational telemetry metrics on port `8002` for scraping:

### Operational Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `patterns_detected_total` | Counter | `pattern_name, timeframe` | Cumulative count of validated occurrences |
| `patterns_rejected_total` | Counter | `pattern_name, error_reason`| Candidates discarded during validation |
| `detection_latency_ms` | Histogram | `detector_type` | Duration of shape detection scans |
| `scanners_cpu_percent` | Gauge | `node_id` | CPU usage of scanning processes |
| `scanners_mem_percent` | Gauge | `node_id` | Memory consumption (RSS) of scanning nodes |
| `scanning_queue_backlog`| Gauge | `queue_priority` | Raw bars waiting in digestion queue |

- **Health Checks (`healthz`)**:
  - `GET /health/liveness`: Returns `200 OK` while loop runs.
  - `GET /health/readiness`: Returns `200 OK` unless the connection to the Redis cache is lost. If lost, returns `503 Service Unavailable`.

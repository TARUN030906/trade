# AI Technical Analysis Engine — Caching, Performance & Monitoring

> High-throughput worker pool mapping, low-latency target indicators memory caching, and Prometheus health instrumentation.

---

## 1. High-Performance Parallel Processing Pipeline

To scale to thousands of instruments across 15 independent timeframes, the engine decouples calculations using a **Master-Worker Process Architecture**.

```
              [ Redis Pub/Sub: Raw Bar Events ]
                              │
                    ┌─────────▼─────────┐
                    │  WorkerRouter     │
                    └─────────┬─────────┘
                              │ Distributes by Instrument Hash
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│Worker Process 1  │ │Worker Process 2  │ │Worker Process N  │
│(Pins: CPU Core 1)│ │(Pins: CPU Core 2)│ │(Pins: CPU Core N)│
│- Runs indicators │ │- Runs indicators │ │- Runs indicators │
│- Runs analyzers  │ │- Runs analyzers  │ │- Runs analyzers  │
└──────────────────┘ └──────────────────┘ └──────────────────┘
```

- **Process Affinity**: Worker processes are launched matching active physical CPU cores using Python's `multiprocessing` or `celery` worker daemons, pinned to specific processor cores using `psutil.Process().cpu_affinity()`.
- **Worker Load Balancing**: High-frequency options contracts (e.g. NIFTY ATM CE/PE) are shared dynamically across workers, while lower-frequency equities are grouped on shared execution pools.

---

## 2. In-Memory Caching Strategy (Redis DB 2 Feature Store)

Calculating full indicator history on every tick is a performance bottleneck. The system stores calculation caches in **Redis DB 2 (AI Feature Store)** to permit incremental updates:

```
[ New Tick ] ──► Fetch last 20 indicator states from Redis (DB 2)
                     │
                     ▼
             Incremental Update (e.g., Update EMA with single price point)
                     │
                     ▼
             Push latest status back to Redis DB 2
```

- **Key Schema**: `feature:{symbol}:{timeframe}`
- **Storage Type**: Redis Hash (`HSET`) or msgpack-binary payloads to minimize deserialization overhead:
  ```json
  {
    "ema_20_value": 19842.15,
    "ema_50_value": 19790.30,
    "rsi_14_prev_avg_gain": 0.42,
    "rsi_14_prev_avg_loss": 0.15,
    "last_swing_high": 19890.30,
    "last_swing_low": 19830.00
  }
  ```
- **TTL Cache Policies**: Set dynamic TTLs to prevent memory leaks:
  - 1-Second / 5-Second / 15-Second caches: TTL 1 Hour.
  - 1-Minute / 5-Minute / 15-Minute caches: TTL 1 Day.
  - Daily / Weekly / Monthly caches: TTL 365 Days (No expiration).

---

## 3. Monitoring Telemetry & Prometheus Metrics

A dedicated metrics thread monitors calculation health, exposing telemetry on port 8001:

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `ai_calc_latency_ms` | Histogram | `instrument, timeframe` | Total time taken to compute indicators + analyzers |
| `ai_calc_failures_total` | Counter | `analyzer_type, error_class`| Number of CPU exceptions thrown during runs |
| `ai_queue_backlog_count` | Gauge | `queue_priority` | Count of bars waiting in worker pipelines |
| `ai_throughput_ticks_sec`| Counter | `worker_id` | Operations completed per second |
| `ai_cache_hit_rate` | Gauge | `node_id` | Hit percent against Redis Feature Store |

---

## 4. Disaster Recovery & Fallback Modes

- **Queue Backpressure**: If worker queue depth exceeds 10,000 requests, drop calculations for historical timeframes (Weekly, Monthly) and prioritize live execution timeframes (1s, 5s, 1m).
- **Core Affinity Failover**: If a worker process crashes, the `WorkerRouter` automatically spawns a replacement worker and redirects pending instrument calculations to prevent processing gaps.

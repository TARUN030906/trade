# AI Decision Support Engine — Integration & Telemetry

> In-memory caches, Pub/Sub channels, worker schedulers, and Prometheus monitoring parameters.

---

## 1. Caching & Feature Database Layout (Redis DB 4)

To support real-time execution queries, the Decision Support Engine stores active intelligence outputs in **Redis DB 4 (Decision Cache)**.

- **Storage Format**: msgpack-encoded binary blobs or Redis Hashes (`HSET`) to minimize retrieval times.
- **Key Schema**: `decision:active:{symbol}:{timeframe}`
- **TTL Cache Policy**:
  - Intraday timeframes (1m to 4h): TTL 24 Hours.
  - Daily / Weekly / Monthly timeframes: TTL 90 Days.

---

## 2. Pub/Sub Broker Channels

- **Input evidence Channel**: `evidence:stream`
  - Ingestion threads listen to this channel to consume analysis outputs from upstream services.
- **Output decision Channel**: `decision:{symbol}:{timeframe}`
  - Downstream services (AI UI, Alert Engine, Chart Overlays) subscribe to these channels to receive structured intelligence updates.

---

## 3. Worker Thread Pool & Concurrency

Processing thousands of instruments requires efficient task scheduling.

- **Process Isolation**: The engine runs on a lightweight `asyncio` event loop. Long-running or heavy CPU tasks (e.g. evaluating complex conflict matrices) are delegated to a thread pool executor to prevent blocking the main network queue.
- **Queue Prioritization**: Heavy datasets (e.g. Daily, Weekly timeframes) are routed to a low-priority queue (`queue_low`), ensuring live-trading intervals (1m, 5m, 15m) are processed with minimum latency.

---

## 4. Operational Monitoring Telemetry

Exposes operational telemetry metrics on port `8003`:

### Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `decision_inference_latency_ms` | Histogram | `instrument, timeframe` | Processing duration from evidence ingestion to publication |
| `active_evidence_count` | Gauge | `instrument` | Count of active evidence packets in buffer |
| `conflict_evaluation_total` | Counter | `conflict_code, severity` | Cumulative count of resolved contradictions |
| `confidence_score_distribution` | Histogram | `timeframe` | Distribution of generated confidence levels |
| `engine_processing_errors` | Counter | `error_type` | Count of runtime exceptions |
| `engine_cpu_utilization` | Gauge | `worker_id` | CPU usage tracker |
| `engine_mem_rss_bytes` | Gauge | `node_id` | Memory workspace gauge |

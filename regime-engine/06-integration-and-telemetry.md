# Market Regime Detection Engine — Integration & Telemetry

> Event bus routing channels, asynchronous prioritization queues, and Prometheus telemetry metrics.

---

## 1. Event Bus Routing Strategy

The final regime calculations are broadcast to downstream consumers via Redis Pub/Sub channels.

- **Primary Broadcast Channel**: `regime:status`
  - Broadcasts structured regime intelligence packets (JSON format) containing current classifications, transition markers, and confidence scores.
- **Symbol-Specific Channels**: `regime:status:{symbol}`
  - Allows consumers (like local chart overlays or execution bots) to subscribe to specific instruments (e.g. `regime:status:NIFTY`).

---

## 2. Asynchronous Queue Processing

To monitor thousands of instruments across multiple timeframes, the engine uses an `asyncio` dispatcher.

- **Priority Routing**:
  - **High-Priority Queue (`queue_high`)**: Ingests lower trading timeframes (1m, 5m, 15m) to ensure real-time signals are processed with low latency ($<50$ms).
  - **Low-Priority Queue (`queue_low`)**: Ingests structural timeframes (4h, Daily, Weekly) where processing speed is less critical.
- **Backpressure Handling**: Discards older tick data if the processing queue depth exceeds 10,000 items, falling back to historical REST queries to sync state.

---

## 3. Operational Telemetry Metrics

Prometheus metrics are exposed on port `8005`:

### Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `regime_detection_latency_ms` | Histogram | `instrument, timeframe` | Latency from data ingestion to final publication |
| `regime_transitions_total` | Counter | `from_regime, to_regime` | Cumulative count of detected regime shifts |
| `regime_confidence_distribution` | Histogram | `regime_type` | Distribution of generated confidence levels |
| `regime_processing_errors` | Counter | `error_type` | Count of runtime exceptions |
| `regime_cpu_utilization` | Gauge | `worker_id` | CPU usage of worker threads |
| `regime_memory_rss_bytes` | Gauge | `node_id` | Memory workspace gauge |

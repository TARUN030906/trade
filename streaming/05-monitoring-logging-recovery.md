# Market Streaming Engine — Monitoring, Logging & Recovery

> Real-time system monitoring, structured JSON logging with tracking IDs, and comprehensive failure recovery procedures.

---

## 1. System Monitoring Scenarios & Metrics

A Prometheus-compatible `/metrics` HTTP endpoint (port 8000) exposes operational parameters scraped by external dashboards (Grafana).

### 1.1 Core Metrics Matrix

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `ws_connection_status` | Gauge | `provider, socket_id` | `1` = Connected, `0` = Disconnected |
| `network_latency_ms` | Histogram | `provider, symbol` | Packet travel time (exchange to local) |
| `dropped_packets_total`| Counter | `provider, socket_id` | Missing sequence gaps count |
| `ws_reconnect_count` | Counter | `provider, cause` | Number of socket restarts |
| `ticks_processed_total`| Counter | `symbol, exchange` | Absolute tick count processed |
| `system_cpu_usage` | Gauge | `node_id` | CPU usage % of streaming container |
| `system_memory_usage` | Gauge | `node_id` | Memory resident set size (RSS) |
| `ingest_queue_depth` | Gauge | `queue_name` | Current count of items in memory queue |
| `pipeline_error_total` | Counter | `stage, error_type` | Code exceptions/validation warnings |

---

## 2. Health Monitor & Liveness Probe

The `HealthMonitor` provides status checks to Docker/Kubernetes container orchestrators:

- **Liveness Probe (`GET /health/liveness`)**: Evaluates if the event loop is active. Returns `HTTP 200 OK` unless the main thread is blocked.
- **Readiness Probe (`GET /health/readiness`)**: Verifies downstream connections. Returns `HTTP 200 OK` (Healthy) or `HTTP 503 Service Unavailable` if:
  - Database is unreachable.
  - Redis connection is broken.
  - Ingestion queue depth $\ge 90\%$.

---

## 3. Structured Logging Architecture

Logs are generated in JSON format to support indexing in Elasticsearch or Grafana Loki. Every log statement includes trace IDs to track data packets across the pipeline.

```json
{
  "timestamp": "2026-07-18T16:04:17.123Z",
  "level": "WARNING",
  "correlation_id": "stream-uuid-7a8b-9c0d",
  "module": "src.validation.validator",
  "event": "tick_validation_failed",
  "details": {
    "symbol": "NIFTY",
    "token": 256265,
    "error": "negative_tick_price",
    "received_price": -150.35,
    "received_volume": 451000
  }
}
```

- **Correlation ID (Trace ID)**: Generated upon receiving a WebSocket packet, or carried over from headers. It persists through the Normalizer, Validator, Aggregator, and Writer log entries.
- **Log Levels**:
  - `DEBUG`: Ingest packet dump, message parse confirmations.
  - `INFO`: Reconnection attempts, system startups.
  - `WARNING`: Out-of-order packets, minor validation failures, database lag.
  - `ERROR`: Token refresh failures, dropped sockets.
  - `CRITICAL`: Queue buffer overflows, database unreachable states.

---

## 4. Failure Recovery Strategy

| Failure Scenario | Impact | System Action & Auto-Recovery Step |
|---|---|---|
| **Internet Interruption** | WS Disconnect | 1. Lock memory queue.<br>2. Set state to `RECONNECTING`.<br>3. Engage `ReconnectionManager` with exponential backoff.<br>4. Re-sync active watchlists upon reconnect. |
| **Provider API Downtime** | Feed Loss | 1. If handshake fails continuously, try secondary redundant feed URL.<br>2. Send alert notification to Admin interface via notifications database. |
| **Duplicate Subscriptions**| Feed Overhead | 1. `SubscriptionManager` maintains active symbol map.<br>2. Requests for already-subscribed symbols are ignored, preventing duplicates on provider sockets. |
| **Invalid JSON Packets** | Parser Exception| 1. Trap exceptions in JSON parser level (`orjson`).<br>2. Dispatch raw payload to system Dead Letter log.<br>3. Continue loop immediately without crashing thread. |
| **Slow Consumers** | Queue Overflow | 1. If worker queues fill up (backpressure), prioritize fresh ticks.<br>2. Drop old ticks from internal memory queue.<br>3. Shift historical bar aggregations to background cron workers during market close. |
| **Database Unavailable** | Bulk Writer Fail | 1. Divert writes to the local SQLite transaction buffer file.<br>2. Monitor network socket to TimescaleDB.<br>3. Replay log in transactions once the database is back online. |
| **Redis Offline** | Pub/Sub Failure | 1. Drop WebSocket client cache lookups; direct API clients to query the database read-replica secondary. |

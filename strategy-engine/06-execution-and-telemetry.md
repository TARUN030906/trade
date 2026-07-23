# Strategy Builder & Execution Framework — Integration & Telemetry

> Event integrations, Redis DB 10 cache tables, and Prometheus operational dashboard telemetry parameters lists.

---

## 1. Event Integration & Execution Triggering

The `ExecutionManager` evaluates strategies using an event-driven loop. This ensures that calculations are performed only when relevant market events occur:

```
  [ Input Subscriptions ]
  - `market:ticks:{symbol}`: Triggers the execution run for strategies tracking the symbol.
  - `portfolio:updates`: Evaluates portfolio constraints (e.g. margin, cash limits) for matching strategies.
  
  [ Output Publications ]
  - `strategy:signals`: Broadcasts generated research signals to decision support and backtesting systems.
  - `strategy:alerts`: Dispatches warnings or notifications to user dashboards.
```

---

## 2. In-Memory Strategy Cache (Redis DB 10)

Active strategy configurations and computed states are cached in **Redis DB 10** to minimize database overhead during execution:

- **Active Strategy Config**: `strategy:config:{strategy_id}`
  - Fields: `name`, `version`, `dag_json_string`, `status`.
- **Node Output Cache**: `strategy:node:output:{strategy_id}:{node_id}`
  - Caches the last computed output value of a node for a given timestamp. This allows child nodes to reuse calculations without re-running parent node logic.
- **Active Signals List**: `strategy:signals:active`
  - List of active signals generated during the current trading session.

---

## 3. Operational Telemetry Metrics

Metrics are exposed on port `8010` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `strategy_execution_latency_ms` | Histogram | `strategy_id, node_id` | Processing latency for single-strategy evaluations |
| `strategy_validation_failures` | Counter | `strategy_id, failure_type`| Total number of DAG compilation validation failures |
| `strategy_signals_generated` | Counter | `strategy_id, signal_type` | Total signals published to the event bus |
| `strategy_errors_total` | Counter | `strategy_id, node_type` | Runtime exceptions during node evaluations |
| `strategy_cpu_utilization` | Gauge | `node_id` | CPU usage of strategy engine workers |
| `strategy_memory_rss_bytes` | Gauge | `node_id` | Memory usage of strategy engine workers |

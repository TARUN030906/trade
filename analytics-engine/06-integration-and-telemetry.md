# Performance Analytics & Research Dashboard — Integration & Telemetry

> Event bus integrations, Redis DB 11 active cache layout, and Prometheus metrics telemetry.

---

## 1. Event Bus Integrations

The `PerformanceAnalytics` engine subscribes to multiple event streams to remain updated:

- **Incoming Subscriptions**:
  - `portfolio:updates`: Updates dashboard indicators (e.g. NAV, Cash charts).
  - `portfolio:pnl`: Updates rolling realized/unrealized PnL figures.
  - `risk:updates`: Recalculates risk indicators (e.g. Sharpe ratio, beta relative metrics).
  - `backtest:completed`: Triggers research databases persistence sequences.
- **Outgoing Publications**:
  - `analytics:reports`: Broadcasts daily or monthly performance report updates to messaging integrations.

---

## 2. In-Memory Active Cache Layout (Redis DB 11)

Active indicators and widget data series are cached in **Redis DB 11 (Performance Cache)** to minimize database read overhead:

- **EOD Performance Array**: `perf:history:daily:{portfolio_id}`
  - Sorted set tracking daily closing equity values. Used to draw equity curve charts quickly.
- **Performance Summary Hash**: `perf:metrics:summary:{portfolio_id}`
  - Fields: `win_rate`, `sharpe_ratio`, `sortino_ratio`, `max_drawdown`, `expectancy`.
- **AI Prediction Index Hash**: `perf:ai:accuracy:{model_version}`
  - Fields: `model_id`, `f1_score`, `precision`, `recall`, `calibration_data`.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8011` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `analytics_dashboard_load_time_ms` | Histogram | `workspace, user_id` | Time taken to load a specialized workspace dashboard |
| `analytics_query_latency_ms` | Histogram | `source, category` | Database read latency for hypertable aggregations |
| `analytics_report_generation_ms` | Histogram | `schedule_type` | Completion time for daily/weekly reports calculations |
| `analytics_widget_refresh_total` | Counter | `widget_id` | Total update refreshes performed on visual charts |
| `analytics_cpu_utilization` | Gauge | `node_id` | CPU usage of analytics engine workers |
| `analytics_memory_rss_bytes` | Gauge | `node_id` | Memory usage of analytics engine workers |

# Market Screener & Intelligent Alert Platform — Integration & Telemetry

> Event bus integrations, Redis DB 13 cache schema layouts, and Prometheus metrics telemetry.

---

## 1. Event Bus Integrations

The `ScreenerEngine` integrates with multiple event streams:

- **Incoming Subscriptions**:
  - `market:ticks`: Ingests price feeds for breakouts and volume spikes scan triggers.
  - `analysis:technical`: Ingests technical indicators and swing structure shifts.
  - `analysis:patterns`: Ingests pattern detection flags (e.g. Doji, Hammer crossings).
  - `analysis:regime`: Ingests active regime state classifications (e.g. Bullish high-vol).
  - `analysis:sentiment`: Ingests news sentiment scores.
  - `portfolio:updates`: Ingests margin and drawdown levels for portfolio rules.
- **Outgoing Publications**:
  - `screener:alerts:active`: Broadcasts approved high-AQS alert notifications to WebSockets channels.
  - `screener:analytics:events`: Publishes analytics tracking metrics to performance databases.

---

## 2. In-Memory Active Cache Layout (Redis DB 13)

Deduplication states and alert rules are cached in **Redis DB 13 (Screener Cache)**:

- **Cooldown Lock Key**: `screener:cooldown:{symbol}:{alert_type}:{timeframe}`
  - String value set to `1` with a TTL matching the cooldown duration (e.g. 15 minutes). Prevents duplicate alerts during active channels.
- **Snooze Status Key**: `screener:snooze:{user_id}:{symbol}`
  - String value set to `1` with a custom TTL (e.g. 1 hour). Mutes notification routing for the user.
- **Current Screener Matches Sets**: `screener:matches:{screener_id}`
  - Set of symbols matching active screen filters (e.g. gainers, high Vol).
- **Recent Alerts Timeline**: `screener:alerts:history`
  - Cap-limited list (`LTRIM` at 1000 items) storing recent alert payloads for the dashboard.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8013` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `screener_evaluation_latency_ms` | Histogram | `screener_id` | Processing latency to compile screen outputs |
| `screener_alert_latency_ms` | Histogram | `priority, channel` | Delay between event trigger and notification delivery |
| `screener_alerts_generated_total` | Counter | `priority, type` | Total alerts created by the decision engine |
| `screener_alerts_delivered_total` | Counter | `channel` | Total notifications successfully dispatched |
| `screener_acknowledgements_total`| Counter | `type` | Total alert read clicks logged |
| `screener_cpu_utilization` | Gauge | `node_id` | CPU usage of screener engine workers |
| `screener_memory_rss_bytes` | Gauge | `node_id` | Memory usage of screener engine workers |

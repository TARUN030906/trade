# Options & Derivatives Intelligence Platform — Integration & Telemetry

> Event bus integrations, Redis DB 12 cache schema channels, and Prometheus telemetry metrics.

---

## 1. Event Bus Integrations

The `DerivativesEngine` integrates with the platform event bus:

- **Incoming Subscriptions**:
  - `market:options:raw`: Ingests real-time tick feeds.
  - `market:underlying:ticks`: Ingests underlying prices (e.g. NIFTY index spot ticks) for calculations.
- **Outgoing Publications**:
  - `derivatives:greeks`: Broadcasts computed option Greeks.
  - `derivatives:oi:alerts`: Publishes significant OI shifts and buildups.
  - `derivatives:flow:block`: Publishes institutional flow, sweeps, and block trades notifications.
  - `derivatives:intelligence:summary`: Publishes consolidated derivatives intelligence to the Decision Support Engine.

---

## 2. In-Memory Active Cache Layout (Redis DB 12)

Calculations are cached in **Redis DB 12 (Derivatives Cache)** to minimize database read overhead:

- **Option Chain Index**: `derivatives:chain:{underlying}:{expiry}`
  - Sorted set of strike prices. Used to retrieve active strikes quickly.
- **Contract Metrics Hash**: `derivatives:contract:metrics:{option_symbol}`
  - Fields: `delta`, `gamma`, `theta`, `vega`, `iv`, `oi`, `volume`, `last_updated`.
- **Intraday PCR Timeseries**: `derivatives:pcr:{underlying}:intraday`
  - List of PCR values with timestamps for active charts plotting.
- **Unusual Flow List**: `derivatives:flow:active`
  - List of active block trade alerts.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8012` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `derivatives_feed_latency_ms` | Histogram | `source` | Time delay between exchange timestamp and platform ingestion |
| `derivatives_greeks_calculation_ms`| Histogram | `underlying` | Processing latency for Greeks calculations per strike |
| `derivatives_oi_processing_time_ms`| Histogram | `underlying` | Processing latency for Open Interest allocations compiles |
| `derivatives_active_contracts_total`| Gauge | `underlying` | Total operational option contracts tracked simultaneously |
| `derivatives_cpu_utilization` | Gauge | `node_id` | CPU usage of derivatives engine workers |
| `derivatives_memory_rss_bytes` | Gauge | `node_id` | Memory usage of derivatives engine workers |

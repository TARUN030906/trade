# Portfolio & Position Management Engine — Snapshots & Telemetry

> EOD & Intraday snapshot metrics schemas, Redis cash and position caches, and Prometheus operational telemetry gauges.

---

## 1. Database Snapshot Histograms & Timelines

To support historical dashboards and visual timelines, the `SnapshotService` records snapshots of portfolio valuation, allocations, and PnL metrics.

### 1.1 End-of-Day (EOD) Snapshot Schema
Written nightly to the `portfolio_eod_snapshots` table:

```json
{
  "snapshot_id": "snap_eod_90823-2394",
  "portfolio_id": "port_2394-10293",
  "timestamp": "2026-07-18T15:40:00Z",
  "cash_balance": 485012.35,
  "portfolio_value": 512390.80,
  "realized_pnl": 1250.00,
  "unrealized_pnl": 27378.45,
  "drawdown_pct": 1.45,
  "asset_allocation": {
    "equity": 60.5,
    "futures": 20.0,
    "options": 5.0,
    "cash": 14.5
  }
}
```

### 1.2 Intraday Snapshot Schema
Logged hourly during market sessions to support intraday trend charting, with a configured retention policy of 30 days.

---

## 2. In-Memory Active Cache Layout (Redis DB 8)

For low-latency queries by UI panels and the AI Assistant, active portfolio states are cached in **Redis DB 8**.

- **Active State Hash**: `portfolio:state:{portfolio_id}`
  - Fields: `total_equity`, `cash_balance`, `margin_used`, `gross_exposure`, `net_exposure`.
- **Open Positions Hash**: `portfolio:positions:{portfolio_id}`
  - Fields: `{symbol}` -> JSON string containing `quantity`, `average_entry_price`, `current_price`, `unrealized_pnl`.

---

## 3. Event Bus Channels & Prometheus Metrics

### 3.1 Pub/Sub Output Channels
- **`portfolio:updates`**: Broadcasts active equity, margin, and exposure changes when valuation updates.
- **`portfolio:pnl`**: Real-time stream of PnL shifts, consumed by high-frequency risk alerting microservices.

### 3.2 Prometheus Telemetry Metrics (Scraped on Port `8008`)

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `portfolio_valuation_latency_ms` | Histogram | `portfolio_id` | Processing latency for single-symbol incremental valuation checks |
| `portfolio_pnl_calc_latency_ms` | Histogram | `portfolio_id` | Latency to compute total unrealized/realized PnL figures |
| `portfolio_snapshot_write_duration_ms`| Histogram| `type` | Time taken to persist EOD/intraday snapshots to TimescaleDB |
| `portfolio_rebalance_alerts` | Counter | `portfolio_id, asset` | Total alerts generated for allocation drift |
| `portfolio_cpu_utilization` | Gauge | `node_id` | CPU usage of portfolio engine worker |
| `portfolio_memory_rss_bytes` | Gauge | `node_id` | Memory workspace gauge |

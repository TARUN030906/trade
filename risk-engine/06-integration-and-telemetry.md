# Risk Management & Risk Analytics Engine — Integration & Telemetry

> Event bus coordination routes, Redis DB 9 risk parameters, and Prometheus monitoring metrics.

---

## 1. Event Bus Routing Strategy

The `RiskEngine` relies on Pub/Sub channels to coordinate updates with other systems:

```
  [ Incoming Subscriptions ]
  - `portfolio:updates`: Triggers incremental position and portfolio risk runs.
  - `market:ticks:{symbol}`: Provides real-time pricing feeds for volatility and liquidity checks.
  - `regime:status`: Ingests active market state trends (e.g. Trend vs. Range, Volatility state).
  
  [ Outgoing Publications ]
  - `risk:updates`: Real-time dashboard updates containing portfolio risk scores and beta values.
  - `risk:alerts`: System warning alerts (e.g., High Leverage, Margin Call warnings).
```

---

## 2. In-Memory Active Cache Layout (Redis DB 9)

Real-time risk scores and concentration HHI values are cached in **Redis DB 9 (Risk Cache)** to support fast UI rendering.

- **Risk Score Hash**: `risk:portfolio:{portfolio_id}`
  - Fields: `overall_risk_score`, `risk_grade`, `confidence`, `last_updated`.
- **Concentration Matrix Hash**: `risk:concentration:{portfolio_id}`
  - Fields: `hhi_instrument`, `hhi_sector`, `hhi_strategy`.
- **Active Alerts List**: `risk:alerts:active:{portfolio_id}`
  - List of active warning JSON events.

---

## 3. Operational Monitoring Telemetry

Metrics are exposed on port `8009` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `risk_calculation_latency_ms` | Histogram | `portfolio_id, step` | Processing latency for single-portfolio risk calculations |
| `risk_stress_test_duration_ms`| Histogram| `scenario` | Execution time for stress test simulations |
| `risk_alerts_published_total` | Counter | `alert_type, severity` | Cumulative counter of generated risk alerts |
| `risk_errors_total` | Counter | `analyzer_type` | Runtime exceptions count within specific analyzers |
| `risk_cpu_utilization` | Gauge | `node_id` | CPU usage of risk engine workers |
| `risk_memory_rss_bytes` | Gauge | `node_id` | Memory workspace gauge |

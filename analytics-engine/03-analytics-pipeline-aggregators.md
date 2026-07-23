# Performance Analytics & Research Dashboard — Pipeline & Aggregators

> Data workflows, TimescaleDB hypertable aggregation queries, and memory rollups caching.

---

## 1. TimescaleDB Continuous Aggregates

To maintain fast loading times for years of trade records, the system runs **TimescaleDB Continuous Aggregates**. This approach performs calculations ahead of time, reducing the need to process raw tables during user queries.

```
       [ Raw Portfolio Metrics Histograms ] (TimescaleDB Table)
                       │
                       ▼ 
         [ Nightly Continuous Rollup ] (Aggregates)
                       │
       ┌───────────────┴───────────────┐
       ▼ (EOD rollup)                  ▼ (Hourly rollup)
 [ portfolio_daily_rollups ]   [ portfolio_hourly_rollups ]
  - open_pnl                    - open_pnl
  - realized_pnl                - realized_pnl
  - total_equity                - total_equity
```

### PostgreSQL Continuous Rollup Definition
```sql
CREATE MATERIALIZED VIEW portfolio_daily_rollups
WITH (timescaledb.continuous) AS
SELECT 
    portfolio_id,
    time_bucket('1 day', timestamp) AS day,
    avg(cash_balance) AS avg_cash,
    last(portfolio_value, timestamp) AS close_equity,
    sum(realized_pnl) AS total_realized_pnl,
    max(drawdown_pct) AS max_daily_drawdown
FROM portfolio_valuations
GROUP BY portfolio_id, day;
```

---

## 2. In-Memory Rollups & Caching (Redis DB 11)

Active calculations and rolling returns are stored in **Redis DB 11 (Performance Cache)**:

- **EOD Performance Array**: `perf:history:daily:{portfolio_id}`
  - Sorted set of daily closing equity values. Used to draw equity curve charts quickly.
- **Rollup Metrics Cache**: `perf:metrics:summary:{portfolio_id}`
  - Fields: `win_rate`, `sharpe_ratio`, `sortino_ratio`, `max_drawdown`, `expectancy`.
  - Cache TTL is set to 300 seconds to balance write updates with fast query reads.
- **AI Prediction Accuracy Indicators**: `perf:ai:accuracy:{model_version}`
  - Caches prediction calibration coordinates.

# Pattern Recognition Engine — Historical Statistics & Analytics

> Database logging, performance validation tracks, and historical outcome aggregator loops.

---

## 1. Analytics Schema Design

The **Historical Statistics Engine** captures and logs every validated pattern event. This performance data is stored in the PostgreSQL schema `market.chart_patterns` and `market.pattern_statistics` to compute long-term success metrics.

```
                  [ Validated Pattern Event ]
                               │
                       ┌───────▼───────┐
                       │ StatsEngine   │
                       └───────┬───────┘
                               │ Writes to
                               ▼
        ┌──────────────────────────────────────────────┐
        │        PostgreSQL Database Tables            │
        │ - market.chart_patterns (instances catalog)  │
        │ - market.pattern_statistics (summaries)      │
        └──────────────────────┬───────────────────────┘
                               │ Aggregated by Cron Jobs
                               ▼
                 [ Pattern Intelligence UI ]
             (Reliability percentages & counts)
```

- **Instances Catalog Schema (`market.chart_patterns`)**:
  - Contains detection ID, timestamp, symbol, timeframe, pattern name, quality score, entry price, stop target, close target, and final status (`SUCCESS`, `FAILURE`, `INVALIDATED_BY_STOP`).

---

## 2. In-Memory Performance Aggregator

To avoid hitting PostgreSQL for mathematical computations on every tick, success statistics are aggregated in background threads and cached inside Redis DB 3 under hash key `stats:patterns:{symbol}:{timeframe}`.

### Caching Metric Fields
```json
{
  "pattern_type": "double_bottom",
  "total_occurrences": 1420,
  "successful_outcomes": 986,
  "failed_outcomes": 434,
  "success_rate_pct": 69.4,
  "average_move_pct": 2.15,
  "false_breakout_rate_pct": 12.4,
  "last_updated": "2026-07-18T16:00:00Z"
}
```

---

## 3. Auto-Labeling Outcome Loop

A background process runs every 10 minutes (or on a calendar cron job) to analyze active patterns in the database and mark their final outcomes.

```
       Get Active Patterns in state 'PENDING'
                         │
        Retrieve last N price bars from TimescaleDB
                         │
                         ▼
             [ Outcome Evaluator Loop ]
              ├─► Did price hit Stop Loss? ──► Mark 'FAILURE'
              ├─► Did price hit Target? ─────► Mark 'SUCCESS'
              └─► Exceeded Max Age Timeout? ─► Mark 'EXPIRED'
```

- **Resolution Rules**:
  - **Success**: Selected price path hits the pattern target price coordinate before touching the stop loss price coordinate.
  - **Failure**: Price intersects the pattern stop level before target completion.
  - **Expired**: Candle age (number of bars since detection) exceeds 120 bars without hitting target or stop levels. Clears stale records to keep the active instances table lightweight.
- **Outcome Statistics Update**: When a pattern is marked `SUCCESS` or `FAILURE`, the engine updates the totals in the cache and increments statistics counters globally.

# TradeMind AI — TimescaleDB Architecture

> Schema: `ts` — Tick Data, OHLCV Hypertables, Option Chain, AI Features, Market Metrics
>
> TimescaleDB extends PostgreSQL with hypertables, continuous aggregates, compression, and retention policies optimized for millions of ticks per day.

---

## 1. Supported Instruments & Timeframes Matrix

### Instruments

| Category | Symbols | Estimated Daily Ticks |
|---|---|---|
| **Index** | NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, SENSEX | ~500K each |
| **NSE F&O Stocks** | ~200 stocks (e.g., RELIANCE, TCS, INFY, HDFCBANK) | ~50K–200K each |
| **MCX Commodities** | CRUDEOIL, GOLD, SILVER, NATURALGAS, COPPER | ~100K each |
| **Options** (per underlying) | ~500–2000 active strikes per index | ~10 ticks/s per strike |

### Timeframes — Full Hierarchy

```
Tick (raw) → 1s → 5s → 15s → 30s → 1m → 3m → 5m → 10m → 15m → 30m → 1h → 1D → 1W → 1M
```

| Timeframe | Source | Storage | Method |
|---|---|---|---|
| **Tick** | Raw feed | Hypertable | Direct insert |
| **1 Second** | Tick rollup | Hypertable | Continuous Aggregate from tick |
| **5 Second** | 1s rollup | Continuous Aggregate | From 1s |
| **15 Second** | 5s rollup | Continuous Aggregate | From 5s |
| **30 Second** | 15s rollup | Continuous Aggregate | From 15s |
| **1 Minute** | 30s rollup | Hypertable (materialized) | Continuous Aggregate from 30s |
| **3 Minute** | 1m rollup | Continuous Aggregate | From 1m |
| **5 Minute** | 1m rollup | Continuous Aggregate | From 1m |
| **10 Minute** | 5m rollup | Continuous Aggregate | From 5m |
| **15 Minute** | 5m rollup | Continuous Aggregate | From 5m |
| **30 Minute** | 15m rollup | Continuous Aggregate | From 15m |
| **1 Hour** | 30m rollup | Continuous Aggregate | From 30m |
| **Daily** | 1h rollup | Hypertable (materialized) | From 1h |
| **Weekly** | Daily rollup | Continuous Aggregate | From daily |
| **Monthly** | Daily rollup | Continuous Aggregate | From daily |

---

## 2. `ts.tick_data` — Raw Tick Hypertable

| Column | Type | Constraints | Description |
|---|---|---|---|
| `time` | TIMESTAMPTZ | NOT NULL | Tick reception time |
| `exchange_time` | TIMESTAMPTZ | NOT NULL | Exchange timestamp |
| `instrument_id` | UUID | NOT NULL | FK → market.instruments.id |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized for perf |
| `exchange` | VARCHAR(10) | NOT NULL | NSE / BSE / MCX |
| `ltp` | NUMERIC(12,2) | NOT NULL | Last traded price |
| `bid` | NUMERIC(12,2) | NULL | Best bid |
| `ask` | NUMERIC(12,2) | NULL | Best ask |
| `bid_qty` | INTEGER | NULL | Bid quantity |
| `ask_qty` | INTEGER | NULL | Ask quantity |
| `volume` | BIGINT | NOT NULL | Cumulative day volume |
| `trade_volume` | INTEGER | NULL | Volume in this tick/trade |
| `oi` | BIGINT | NULL | Open interest |
| `oi_change` | BIGINT | NULL | OI change from previous |
| `total_buy_qty` | BIGINT | NULL | Total buy side qty |
| `total_sell_qty` | BIGINT | NULL | Total sell side qty |
| `trades` | INTEGER | NULL | Cumulative trades |

**Hypertable Config:**
- Partition column: `time`
- Chunk interval: `1 hour` (optimized for high-frequency ingest)
- Space partition: `symbol` (8 partitions)

**Indexes:**
- `idx_tick_time` — BTREE on `time DESC` (primary lookup)
- `idx_tick_symbol_time` — BTREE on `(symbol, time DESC)` (per-symbol query)
- `idx_tick_instrument_time` — BTREE on `(instrument_id, time DESC)` (join path)

**Compression:**
- Enabled after **1 day**
- Segment by: `symbol`
- Order by: `time DESC`
- Expected compression ratio: **10–15x**

**Retention:**
- Drop raw ticks after **90 days**
- Compressed ticks retained for 90 days

---

## 3. `ts.ohlcv_1s` — 1-Second Candles

| Column | Type | Constraints | Description |
|---|---|---|---|
| `bucket` | TIMESTAMPTZ | NOT NULL | 1-second bucket start |
| `instrument_id` | UUID | NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized |
| `open` | NUMERIC(12,2) | NOT NULL | Open price |
| `high` | NUMERIC(12,2) | NOT NULL | High price |
| `low` | NUMERIC(12,2) | NOT NULL | Low price |
| `close` | NUMERIC(12,2) | NOT NULL | Close price |
| `volume` | BIGINT | NOT NULL | Sum of trade volume |
| `vwap` | NUMERIC(12,4) | NULL | Volume-weighted avg price |
| `trades` | INTEGER | NULL | Trade count |
| `oi` | BIGINT | NULL | Last OI in bucket |
| `bid` | NUMERIC(12,2) | NULL | Last bid |
| `ask` | NUMERIC(12,2) | NULL | Last ask |

**Continuous Aggregate from `tick_data`:**
```
bucket = time_bucket('1 second', time)
open = first(ltp, time)
high = max(ltp)
low = min(ltp)
close = last(ltp, time)
volume = sum(trade_volume)
vwap = sum(ltp * trade_volume) / sum(trade_volume)
trades = count(*)
oi = last(oi, time)
```

**Refresh Policy:** Real-time (every 1 second), lag: 5 seconds

**Compression:** After 7 days, segment by `symbol`, order by `bucket DESC`

**Retention:** Drop after 30 days

---

## 4. OHLCV Continuous Aggregate Hierarchy

All higher timeframes share the **same column structure** as `ohlcv_1s`. They are continuous aggregates cascading upward:

| View Name | Bucket | Source | Compression After | Retention |
|---|---|---|---|---|
| `ts.ohlcv_5s` | 5 seconds | `ohlcv_1s` | 14 days | 30 days |
| `ts.ohlcv_15s` | 15 seconds | `ohlcv_5s` | 14 days | 30 days |
| `ts.ohlcv_30s` | 30 seconds | `ohlcv_15s` | 14 days | 60 days |
| `ts.ohlcv_1m` | 1 minute | `ohlcv_30s` | 30 days | 1 year |
| `ts.ohlcv_3m` | 3 minutes | `ohlcv_1m` | 60 days | 2 years |
| `ts.ohlcv_5m` | 5 minutes | `ohlcv_1m` | 60 days | 3 years |
| `ts.ohlcv_10m` | 10 minutes | `ohlcv_5m` | 90 days | 3 years |
| `ts.ohlcv_15m` | 15 minutes | `ohlcv_5m` | 90 days | 3 years |
| `ts.ohlcv_30m` | 30 minutes | `ohlcv_15m` | 180 days | 5 years |
| `ts.ohlcv_1h` | 1 hour | `ohlcv_30m` | 1 year | 10 years |
| `ts.ohlcv_1d` | 1 day | `ohlcv_1h` | Never | Forever |
| `ts.ohlcv_1w` | 1 week | `ohlcv_1d` | Never | Forever |
| `ts.ohlcv_1mo` | 1 month | `ohlcv_1d` | Never | Forever |

### Aggregate Logic (uniform across all levels)

```
open  = first(source.open, source.bucket)
high  = max(source.high)
low   = min(source.low)
close = last(source.close, source.bucket)
volume = sum(source.volume)
vwap  = last computed VWAP
trades = sum(source.trades)
oi    = last(source.oi, source.bucket)
```

### Refresh Policy per Level

| Level | Refresh Interval | Start Offset | End Offset |
|---|---|---|---|
| 1s → 5s | 5 seconds | 30 seconds | 5 seconds |
| 5s → 15s | 15 seconds | 1 minute | 15 seconds |
| 15s → 30s | 30 seconds | 2 minutes | 30 seconds |
| 30s → 1m | 1 minute | 5 minutes | 1 minute |
| 1m → 3m/5m | 1 minute | 10 minutes | 1 minute |
| 5m → 10m/15m | 5 minutes | 30 minutes | 5 minutes |
| 15m → 30m | 15 minutes | 1 hour | 15 minutes |
| 30m → 1h | 30 minutes | 2 hours | 30 minutes |
| 1h → 1D | 1 hour | 1 day | 1 hour |
| 1D → 1W/1M | 1 day | 7 days | 1 day |

---

## 5. `ts.option_chain_snapshots` — Option Chain Hypertable

| Column | Type | Constraints | Description |
|---|---|---|---|
| `time` | TIMESTAMPTZ | NOT NULL | Snapshot time |
| `underlying_symbol` | VARCHAR(30) | NOT NULL | NIFTY, BANKNIFTY, etc. |
| `expiry_date` | DATE | NOT NULL | Expiry |
| `strike_price` | NUMERIC(12,2) | NOT NULL | Strike |
| `option_type` | VARCHAR(2) | NOT NULL, CHECK IN ('CE','PE') | Call / Put |
| `instrument_id` | UUID | NOT NULL | Option instrument ID |
| `ltp` | NUMERIC(12,2) | NOT NULL | Option LTP |
| `bid` | NUMERIC(12,2) | NULL | Best bid |
| `ask` | NUMERIC(12,2) | NULL | Best ask |
| `volume` | BIGINT | NOT NULL | Day volume |
| `oi` | BIGINT | NOT NULL | Open interest |
| `oi_change` | BIGINT | NULL | OI change |
| `iv` | NUMERIC(8,4) | NULL | Implied volatility |
| `delta` | NUMERIC(8,5) | NULL | Delta |
| `gamma` | NUMERIC(8,5) | NULL | Gamma |
| `theta` | NUMERIC(8,5) | NULL | Theta |
| `vega` | NUMERIC(8,5) | NULL | Vega |
| `intrinsic_value` | NUMERIC(12,2) | NULL | Intrinsic value |
| `time_value` | NUMERIC(12,2) | NULL | Time value |
| `underlying_price` | NUMERIC(12,2) | NOT NULL | Underlying spot |

**Hypertable Config:**
- Partition column: `time`
- Chunk interval: `1 day`
- Space partition: `underlying_symbol` (4 partitions)

**Indexes:**
- `idx_oc_underlying_expiry_strike_time` — BTREE on `(underlying_symbol, expiry_date, strike_price, option_type, time DESC)` — primary chain query
- `idx_oc_instrument_time` — BTREE on `(instrument_id, time DESC)`

**Compression:**
- After 7 days
- Segment by: `underlying_symbol, expiry_date, strike_price, option_type`
- Order by: `time DESC`

**Retention:** Drop after 1 year

### OI Aggregate View: `ts.option_oi_daily`

Continuous aggregate on `option_chain_snapshots`:

| Column | Type | Description |
|---|---|---|
| `bucket` | TIMESTAMPTZ (1 day) | Day |
| `underlying_symbol` | VARCHAR(30) | Underlying |
| `expiry_date` | DATE | Expiry |
| `strike_price` | NUMERIC(12,2) | Strike |
| `option_type` | VARCHAR(2) | CE / PE |
| `max_oi` | BIGINT | Day max OI |
| `min_oi` | BIGINT | Day min OI |
| `close_oi` | BIGINT | EOD OI |
| `oi_change` | BIGINT | Net OI change |
| `max_volume` | BIGINT | Max volume |
| `avg_iv` | NUMERIC(8,4) | Avg IV |

### PCR View: `ts.pcr_snapshots`

Continuous aggregate on `option_chain_snapshots`:

| Column | Type | Description |
|---|---|---|
| `bucket` | TIMESTAMPTZ (5 minutes) | 5-min bucket |
| `underlying_symbol` | VARCHAR(30) | Underlying |
| `expiry_date` | DATE | Expiry |
| `total_call_oi` | BIGINT | Sum call OI |
| `total_put_oi` | BIGINT | Sum put OI |
| `pcr` | NUMERIC(6,3) | Put-Call Ratio |
| `total_call_volume` | BIGINT | Sum call volume |
| `total_put_volume` | BIGINT | Sum put volume |
| `volume_pcr` | NUMERIC(6,3) | Volume-based PCR |

---

## 6. `ts.features` — AI Feature Store Hypertable

| Column | Type | Constraints | Description |
|---|---|---|---|
| `time` | TIMESTAMPTZ | NOT NULL | Feature computation time |
| `instrument_id` | UUID | NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Symbol |
| `timeframe` | VARCHAR(5) | NOT NULL | Feature timeframe |
| `feature_vector` | JSONB | NOT NULL | All computed features |
| `sma_20` | NUMERIC(12,4) | NULL | SMA 20 |
| `sma_50` | NUMERIC(12,4) | NULL | SMA 50 |
| `sma_200` | NUMERIC(12,4) | NULL | SMA 200 |
| `ema_12` | NUMERIC(12,4) | NULL | EMA 12 |
| `ema_26` | NUMERIC(12,4) | NULL | EMA 26 |
| `rsi_14` | NUMERIC(6,2) | NULL | RSI 14 |
| `macd` | NUMERIC(10,4) | NULL | MACD |
| `macd_signal` | NUMERIC(10,4) | NULL | MACD Signal |
| `macd_histogram` | NUMERIC(10,4) | NULL | MACD Histogram |
| `bollinger_upper` | NUMERIC(12,4) | NULL | BB Upper |
| `bollinger_lower` | NUMERIC(12,4) | NULL | BB Lower |
| `atr_14` | NUMERIC(10,4) | NULL | ATR 14 |
| `adx_14` | NUMERIC(6,2) | NULL | ADX 14 |
| `obv` | BIGINT | NULL | OBV |
| `vwap` | NUMERIC(12,4) | NULL | VWAP |
| `stochastic_k` | NUMERIC(6,2) | NULL | Stochastic %K |
| `stochastic_d` | NUMERIC(6,2) | NULL | Stochastic %D |
| `cci_20` | NUMERIC(10,4) | NULL | CCI 20 |
| `williams_r` | NUMERIC(6,2) | NULL | Williams %R |
| `mfi_14` | NUMERIC(6,2) | NULL | MFI 14 |
| `volume_sma_20` | BIGINT | NULL | Volume SMA 20 |
| `volume_ratio` | NUMERIC(6,3) | NULL | Volume / Volume SMA |
| `price_momentum_5` | NUMERIC(8,4) | NULL | 5-period momentum |
| `price_momentum_10` | NUMERIC(8,4) | NULL | 10-period momentum |
| `volatility_20` | NUMERIC(8,4) | NULL | 20-period volatility |
| `returns_1` | NUMERIC(8,6) | NULL | 1-period return |
| `returns_5` | NUMERIC(8,6) | NULL | 5-period return |
| `returns_10` | NUMERIC(8,6) | NULL | 10-period return |
| `sentiment_score` | NUMERIC(4,3) | NULL | News sentiment |

**Hypertable Config:**
- Partition column: `time`
- Chunk interval: `1 day`
- Space partition: `symbol` (4 partitions)

**Indexes:**
- `idx_features_symbol_time` — BTREE on `(symbol, timeframe, time DESC)`
- `idx_features_instrument_time` — BTREE on `(instrument_id, timeframe, time DESC)`

**Compression:** After 7 days, segment by `symbol, timeframe`, order by `time DESC`

**Retention:** 2 years

---

## 7. `ts.model_inference_log` — Inference Audit Trail

| Column | Type | Constraints | Description |
|---|---|---|---|
| `time` | TIMESTAMPTZ | NOT NULL | Inference time |
| `model_version_id` | UUID | NOT NULL | Model version |
| `instrument_id` | UUID | NOT NULL | Target instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Symbol |
| `input_hash` | VARCHAR(64) | NOT NULL | SHA-256 of input features |
| `prediction` | VARCHAR(10) | NOT NULL | BUY / SELL / NEUTRAL |
| `confidence` | NUMERIC(5,3) | NOT NULL | Confidence |
| `raw_probabilities` | JSONB | NOT NULL | All class probabilities |
| `inference_latency_ms` | INTEGER | NOT NULL | Inference time in ms |
| `feature_snapshot_id` | UUID | NULL | Link to features row |

**Hypertable Config:**
- Partition: `time`, chunk: `1 day`

**Indexes:**
- `idx_inference_log_symbol_time` — BTREE on `(symbol, time DESC)`

**Compression:** After 7 days

**Retention:** 1 year

---

## 8. `ts.market_metrics` — Aggregated Market Metrics

| Column | Type | Constraints | Description |
|---|---|---|---|
| `time` | TIMESTAMPTZ | NOT NULL | Metric time |
| `metric_type` | VARCHAR(30) | NOT NULL | e.g., 'advance_decline', 'sector_performance' |
| `scope` | VARCHAR(20) | NOT NULL | 'NSE', 'BSE', 'MCX', 'GLOBAL' |
| `values` | JSONB | NOT NULL | Metric-specific data |

**Hypertable:** Partition on `time`, chunk: `1 day`

**Indexes:**
- `idx_market_metrics_type_time` — BTREE on `(metric_type, scope, time DESC)`

---

## 9. Compression Strategy Summary

| Hypertable | Chunk Interval | Compress After | Segment By | Order By | Est. Ratio |
|---|---|---|---|---|---|
| `tick_data` | 1 hour | 1 day | `symbol` | `time DESC` | 10–15× |
| `ohlcv_1s` | 1 day | 7 days | `symbol` | `bucket DESC` | 8–12× |
| `ohlcv_1m` | 1 week | 30 days | `symbol` | `bucket DESC` | 8–10× |
| `ohlcv_1d` | 1 month | Never | — | — | — |
| `option_chain_snapshots` | 1 day | 7 days | `underlying, expiry, strike, type` | `time DESC` | 10–15× |
| `features` | 1 day | 7 days | `symbol, timeframe` | `time DESC` | 5–8× |
| `model_inference_log` | 1 day | 7 days | `symbol` | `time DESC` | 8–10× |

---

## 10. Retention Policy Summary

| Hypertable / Aggregate | Retain | After Retention |
|---|---|---|
| `tick_data` | 90 days | Dropped |
| `ohlcv_1s` | 30 days | Dropped |
| `ohlcv_5s` → `ohlcv_30s` | 30–60 days | Dropped |
| `ohlcv_1m` | 1 year | Dropped |
| `ohlcv_3m` → `ohlcv_5m` | 2–3 years | Dropped |
| `ohlcv_10m` → `ohlcv_15m` | 3 years | Dropped |
| `ohlcv_30m` | 5 years | Dropped |
| `ohlcv_1h` | 10 years | Dropped |
| `ohlcv_1d`, `1w`, `1mo` | Forever | Never dropped |
| `option_chain_snapshots` | 1 year | Dropped |
| `features` | 2 years | Dropped |
| `model_inference_log` | 1 year | Dropped |
| `market_metrics` | 5 years | Dropped |

---

## 11. Partitioning Strategy

```mermaid
graph LR
    subgraph "tick_data — Multi-dimensional Partitioning"
        A["Dimension 1: time (1-hour chunks)"]
        B["Dimension 2: symbol (8 hash partitions)"]
        A --> C["Chunk: 2024-07-18 09:00–10:00, symbols 0–24"]
        A --> D["Chunk: 2024-07-18 09:00–10:00, symbols 25–49"]
        B --> C
        B --> D
    end
```

| Table | Time Partition | Space Partition | Rationale |
|---|---|---|---|
| `tick_data` | 1 hour | 8 (by symbol hash) | High ingest, narrow time queries per symbol |
| `ohlcv_1s` | 1 day | None | Moderate volume, time-based queries |
| `ohlcv_1m` | 1 week | None | Lower volume |
| `ohlcv_1d` | 1 month | None | Very low volume |
| `option_chain_snapshots` | 1 day | 4 (by underlying) | Multi-underlying queries |
| `features` | 1 day | 4 (by symbol hash) | Per-symbol feature lookup |

---

## 12. Query Optimization

### Fast Query Patterns

| Query Pattern | Optimized By | Expected Latency |
|---|---|---|
| "Latest tick for NIFTY" | Redis cache (primary), `idx_tick_symbol_time` (fallback) | < 1ms (Redis), < 5ms (DB) |
| "1-min candles for RELIANCE, last 500 bars" | `ohlcv_1m` continuous aggregate, `idx on (symbol, bucket)` | < 10ms |
| "Daily candles for NIFTY, 5 years" | `ohlcv_1d` (small dataset, no compression) | < 5ms |
| "Option chain for NIFTY Jul expiry" | `idx_oc_underlying_expiry_strike_time` composite | < 15ms |
| "AI features for AAPL, last 200 bars" | `idx_features_symbol_time` | < 10ms |
| "Max OI strike for BANKNIFTY" | `option_oi_daily` aggregate | < 5ms |
| "PCR trend for NIFTY" | `pcr_snapshots` aggregate | < 5ms |

### Index-Only Scans

All continuous aggregates are materialized, meaning queries hit pre-computed data, not raw ticks. This ensures:
- **Chart rendering** never touches `tick_data` for timeframes ≥ 1s
- **Indicator calculations** always use materialized `ohlcv_*` views
- **Option analytics** use `option_oi_daily` and `pcr_snapshots`

### Write Optimization

| Technique | Description |
|---|---|
| **Batch inserts** | Tick data inserted in batches of 1000 rows per `COPY` statement |
| **Asynchronous compression** | Compression job runs as background worker, no write path impact |
| **WAL optimization** | `synchronous_commit = off` for tick inserts (acceptable latency vs durability tradeoff) |
| **Parallel workers** | `timescaledb.max_background_workers = 8` for compression/aggregation |
| **Connection pooling** | PgBouncer with transaction-mode pooling for high concurrency |

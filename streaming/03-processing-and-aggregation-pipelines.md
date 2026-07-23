# Market Streaming Engine — Processing & Aggregation Pipelines

> Ingestion verification, data mapping, tick consolidation, and multi-timeframe candle aggregations.

---

## 1. Tick Normalization & Validation Flow

Every incoming tick is parsed and processed through a linear, non-blocking pipeline.

```mermaid
graph TD
    Raw[Raw WS Packet] --> Parser[Fast JSON parser orjson]
    Parser --> Normalizer[DataNormalizer]
    Normalizer --> Validator[DataValidator]
    
    Validator -->|Valid Tick| Queue[Tick Processor Queue]
    Validator -->|Invalid / Corrupted| Dead[Dead Letter Log / Warnings]
    
    Queue --> Deduplicate[Duplicate Detector]
    Deduplicate --> OutOfOrder[Out-of-Order Sequencer]
    OutOfOrder --> Target[Tick Dispatch & Aggregation]
```

### 1.1 Data Normalizer (`DataNormalizer`)
- Extracts raw exchange fields into a uniform memory object.
- **Normalized Schema**:
  ```python
  class NormalizedTick:
      instrument_token: int         # Numeric identifier
      symbol: str                   # Exchange ticker symbol
      exchange: str                 # NSE / BSE / MCX
      ltp: float                    # Last traded price
      bid_price: float              # Current best bid
      ask_price: float              # Current best ask
      bid_qty: int                  # Best bid depth quantity
      ask_qty: int                  # Best ask depth quantity
      volume: int                   # Cumulative day volume
      oi: int                       # Open Interest (F&O only)
      oi_change: int                # Day change in OI
      vwap: float                   # Volume-weighted average price
      exchange_timestamp: float     # UNIX epoch seconds (from exchange)
      received_timestamp: float     # UNIX epoch seconds (local reception)
  ```

### 1.2 Data Validator (`DataValidator`)
The validator evaluates every tick against strict rules. Out-of-bounds metrics are routed to a telemetry warning handler:

| Rule Name | Checked Fields | Criteria | Recovery Action |
|---|---|---|---|
| **Zero/Negative Check** | `ltp`, `bid_price`, `ask_price` | Price $\le 0.0$ | Discard and log ERROR |
| **Negative Volume** | `volume`, `trade_volume` | Volume $< 0$ | Discard and log WARNING |
| **Timestamp Drift** | `exchange_timestamp` | $|received - exchange| > 60$ seconds | Flag log, let tick pass (stale feed warning) |
| **Bid/Ask Cross** | `bid_price`, `ask_price`| `bid_price` $\ge$ `ask_price` | Log WARNING, proceed (market invert/arbitrage) |
| **Invalid Instrument** | `instrument_token` | Token not found in active cached list | Discard, query DB metadata API |
| **Market Hours Audit**| `received_timestamp` | Outside defined market session | Log INFO, check for post-close adjustment ticks |

---

## 2. In-Memory OHLC Generator (`OHLCGenerator`)
To scale to millions of ticks, the system constructs candles using in-memory rolling states instead of performing relational database updates.

- **Storage Structure**: Flat dictionary with fixed arrays:
  ```python
  # Memory representation for an instrument
  {
      "token_12345": {
          "open": 19842.15,
          "high": 19890.30,
          "low": 19830.00,
          "close": 19875.40,
          "volume_offset": 120500,  # Starting volume of this candle
          "trades_count": 482,
          "vwap_numerator": 956488921.20,
          "vwap_denominator": 48200
      }
  }
  ```

---

## 3. Cascading Aggregation Pipeline (`TimeframeAggregator`)

The aggregation system runs automatically. Timeframes cascade sequentially to minimize redundant CPU calculations.

```
Tick Feed 
  │
  ▼
1-Sec Engine (Rolls raw ticks)
  │
  ├─(dispatch: Redis pub/sub)
  ▼
5-Sec Engine (Rolls 1-Sec slots)
  │
  ├─(dispatch: Redis pub/sub)
  ▼
10-Sec / 15-Sec / 30-Sec Engines (Rolls 5-Sec slots)
  │
  ▼
1-Min Engine (Rolls 30-Sec slots) ──► Materialize to TimescaleDB & Redis Cache
  │
  ▼
3-Min / 5-Min / 10-Min / 15-Min Engines (Rolls 1-Min slots)
  │
  ▼
30-Min / 1-Hour / 4-Hour Engines (Rolls 15-Min / 1-Hour slots)
  │
  ▼
Daily / Weekly / Monthly Engines (Rolls 1-Hour / Daily slots)
```

### Aggregation Rules
- **Volume**: Computed as $Volume_{Current} = volume_{last\_tick} - volume_{offset\_start}$.
- **VWAP**: Cumulative ticks. Calculation: $VWAP = \frac{\sum (Price \times TradeVolume)}{\sum TradeVolume}$.
- **Time Bucket Alignment**: Truncate time slots using floor divisions to ensure consistent candle boundaries:
  - Example: A 5-min candle bucket for `16:04:17` aligns to `16:00:00`.
  - Python calculation: `bucket_start = (timestamp // period_seconds) * period_seconds`.

---

## 4. Market Snapshot Generator (`MarketSnapshotGenerator`)

Updates sector standings, net gains, and trading activity metrics in memory every 1 second.
- **Top Gainers & Losers**: Compute percent change from close: $\frac{ltp - close}{close} \times 100$. Update a Redis Sorted Set (ZSET) `snapshot:{exchange}:{segment}` where the score is `change_pct`.
- **Sector Indexes**: Compute weight-averaged price transitions for sectors (e.g. IT, Bank, Pharma) and publish aggregated score ticks back to the internal bus.

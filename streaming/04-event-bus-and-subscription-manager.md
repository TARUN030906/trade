# Market Streaming Engine — Event Bus & Data Persistence

> Decoupled communication channels, message routing, and reliable batch database writers.

---

## 1. Event Bus Architecture (Pub/Sub)

The engine implements a Redis-backed Pub/Sub architecture. Downstream consumers subscribe to dedicated channels, isolating them from ingestion spikes and database latency.

```
       [ Normalised & Validated Ticks ]
                     │
                     ▼
             ┌───────────────┐
             │EventDispatcher│
             └───────┬───────┘
                     │ Publishes to Redis
                     ▼
        ┌────────────────────────────────────────────────────────┐
        ▼                        ▼                               ▼
  Channel: `tick:NIFTY`   Channel: `ohlcv:1m:RELIANCE`    Channel: `snap:NSE`
        │                        │                               │
  ┌─────┴─────┐            ┌─────┴─────┐                   ┌─────┴─────┐
  ▼           ▼            ▼           ▼                   ▼           ▼
[Charts]  [Trading]   [Indicators]  [AI Engine]       [Sectors]  [Dashboard]
```

### Channel Routing Blueprint

| Channel / Pattern | Publisher | Content | Frequency |
|---|---|---|---|
| `tick:{symbol}` | `EventDispatcher` | Raw tick JSON (LTP, bid, ask, volume) | Real-time (tick-by-tick) |
| `ohlcv:{timeframe}:{symbol}` | `TimeframeAggregator` | Finished candle (O, H, L, C, V, VWAP) | End of timeframe bucket |
| `snapshot:{exchange}:{segment}`| `SnapshotGenerator` | Gainers/Losers, sector indices | Every 1 second |
| `system:status` | `HealthMonitor` | Connection state, latency metrics | Every 5 seconds |

---

## 2. Event Dispatcher & Message Queue (Backpressure Control)

During high-volatility sessions (e.g., market open, news announcements), ticks can surge up to 2,000+ per second. The system implements a **Sliding-Window Ring Queue** to handle spikes and prevent system overload.

```
Incoming Ticks ──► [ Ingestion Queue (Memory Buffer) ] ──► Worker Thread
                        │ (Capacity Limit: 50,000)
                        ├─► If normal: Process immediately
                        │
                        └─► If slow consumer backpressure:
                            ├─► Log warning
                            ├─► Evict oldest tick in queue (FIFO)
                            └─► Drop historical / latency-expired ticks
```

- **Queue Class**: Thread-safe lock-free queue (`asyncio.Queue` or collections `deque` managed by a single worker thread).
- **Backpressure Strategy**:
  - **Threshold**: If Queue depth > 80% (40,000 items), start dropping historical/backtest ticks.
  - **Critical Alert**: If Queue depth reaches 100% capacity (50,000 items), drop the oldest ticks (FIFO eviction) and raise a System Critical status code via the health monitor.

---

## 3. Data Persistence Manager (`DataPersistenceManager`)

Direct PostgreSQL writes for every tick will crash the database due to connection locking. Instead, we use a dual-layer persistence system:

```mermaid
graph TD
    TickInput[Normalized Ticks] --> PersistManager[DataPersistenceManager]
    
    PersistManager -->|Sync updates| Redis[Redis DB 0 - Live Quote Cache]
    PersistManager -->|Push to| RingBuffer[Memory Ring Buffer - 1000 items]
    
    RingBuffer -->|Buffer full / 50ms pulse| CopyThread[Background Writer Thread]
    CopyThread -->|Binary pg_copy| Timescale[TimescaleDB tick_data Hypertable]
```

### 3.1 Live Quote Updates (Redis)
- Every tick triggers a non-blocking `HSET` to Redis DB 0 (`quote:{symbol}`). This updates the live price cache instantly.
- Redis Pipeline compiles updates in batches of 50 to optimize network transport.

### 3.2 Bulk Database Ingestion (TimescaleDB)
- **Ingestion Technique**: Use PostgreSQL's raw **binary `COPY` protocol** instead of standard `INSERT` statements. `COPY` runs about 5-10 times faster by writing directly to the table representation.
- **Batching Thresholds**:
  - **Buffer Limit**: 1,000 ticks.
  - **Timeout Limit**: 50 milliseconds.
  - *Whichever is met first triggers the bulk flush command.*
- **Fallback Queue**: If TimescaleDB goes offline, write batches to an on-disk SQLite buffer or key-private persistent files. Once connection is restored, replay the log sequentially (write-ahead log fallback).

# Market Streaming Engine — Performance & Scaling

> High-throughput microsecond-tuned processing structures, memory optimization profiles, and horizontal scaling strategies.

---

## 1. Sub-10ms Processing Optimization (CPU & Memory)

To achieve sub-10ms processing latency for 100,000+ ticks/minute, the streaming engine implements low-level optimizations at the compiler and memory footprint level.

### 1.1 CPU Optimizations & Event Loop Tuning
- **uvloop Event Loop**: The application overrides standard `asyncio` loop with Libuv (`uvloop.install()`). This speeds up network IO and task scheduling from $\sim 15\mu\text{s}$ down to $\sim 4\mu\text{s}$ per task.
- **orjson Parsing**: Serialization/Deserialization uses `orjson`. It is written in Rust and converts JSON directly to Python objects without intermediate dictionary overhead:
  ```python
  # High-throughput parse pattern
  tick_data = orjson.loads(websocket_frame_bytes)
  ```
- **Cython / PyPy Execution**: Performance-critical modules (`DataNormalizer`, `Validator`, and first-level `OHLCGenerator` aggregations) are compiled using Cython into C extensions (`.so` / `.pyd` files) or run under the PyPy JIT compiler.

### 1.2 Memory Optimization Profiles
- **Object Slots**: We restrict dynamic dictionary allocation on tick objects using Python `__slots__`:
  ```python
  class NormalizedTick:
      __slots__ = (
          "instrument_token", "symbol", "exchange", "ltp", "bid_price", 
          "ask_price", "bid_qty", "ask_qty", "volume", "oi", "oi_change", 
          "vwap", "exchange_timestamp", "received_timestamp"
      )
  ```
  *This reduces object memory footprint by up to 60-70% and speeds up attribute access.*
- **Pre-Allocated Arrays**: The in-memory aggregators use `numpy.ndarray` with pre-allocated buffer allocations rather than dynamic resizing lists to prevent garbage-collector (GC) latency spikes (GC pause stutters).
- **Manual GC Sweep**: The Python garbage collector is configured to run at off-peak hours (e.g. 15:45 IST) or triggered manually in phases:
  ```python
  import gc
  gc.disable()  # Disable automatic GC during active trading session
  ```

---

## 2. Event Loop Backpressure & Task Scheduling

```
           [ Ingest Worker Task ]
                     │
         Adds to lock-free deque
                     │
                     ▼
          [ In-Memory Ring Buffer ]
                     │
        Runs inside asyncio event loop
                     │
       ┌─────────────┴─────────────┐
       ▼                           ▼
[ DB Batch Task ]          [ Pub/Sub Task ]
 (Yields every 50ms)        (Yields every tick)
```

To prevent event loop starvation:
- Database writes run in separate threads using `loop.run_in_executor()` so that file/network blocking writes do not freeze the main event loop.
- Batch sweeps are done asynchronously using a timer tick:
  ```python
  # Non-blocking batch sweep pattern
  async def db_writer_loop():
      while True:
          await asyncio.sleep(0.05)  # Yield loop back to WS readers every 50ms
          await flush_buffer_to_timescaledb()
  ```

---

## 3. Future Scalability Strategy

When tick frequency grows from 100,000/minute to 1,000,000+/minute (e.g. index options expiration day), scaling must occur horizontally.

### Horizontal Scaling via Partitioned Ingest Clusters

```
                         [ Market Feed Provider ]
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         ▼                           ▼                           ▼
 ┌───────────────┐           ┌───────────────┐           ┌───────────────┐
 │Ingest Node 1  │           │Ingest Node 2  │           │Ingest Node 3  │
 │(NIFTY symbols)│           │(BANKNIFTY sym)│           │(Commodities)  │
 └───────┬───────┘           └───────┬───────┘           └───────┬───────┘
         │                           │                           │
         └───────────────────────────┼───────────────────────────┘
                                     │ Publishes to
                                     ▼
                      ┌─────────────────────────────┐
                      │    Redis Cluster Bus        │
                      │ (3 Master Shards / PubSub)  │
                      └──────────────┬──────────────┘
                                     │
             ┌───────────────────────┴───────────────────────┐
             ▼                                               ▼
     ┌───────────────┐                               ┌───────────────┐
     │  Consumers    │                               │ Database      │
     │  (Paper Trade)│                               │ Persistence   │
     └───────────────┘                               └───────────────┘
```

1. **Partitioning by Group**: Split ingestion nodes globally by instrument groups. Node 1 subscribes to high-frequency index options, Node 2 to equities, and Node 3 to commodities.
2. **Stateless Ingestion**: The streaming collectors remain completely stateless. They only validate, normalize, and push to the Redis broker. Downstream scaling is achieved by clustering Redis (Redis Cluster).
3. **Consolidator Nodes**: Build dedicated consumer subscriber groups using Redis Consumer Groups (Streams) to parse charts and indicators in parallel across horizontal consumer nodes.

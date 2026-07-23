# Market Streaming Engine — Overview & Folder Structure

> An independent, institutional-grade Market Data Connector & Real-Time Streaming Engine. It operates as the sole ingestion gateway, decoupling the market data provider feed from downstream consumers.

---

## 1. Service Architecture & Component Diagram

This service functions as an asynchronous ingestion pipeline. External providers feed the **Market Data Adapter Layer**, which normalizes, validates, and dispatches data to an Event Bus (Redis Pub/Sub) and a raw persistency queue.

```
                  ┌───────────────────────────────┐
                  │    Market Data Provider       │
                  │   (WebSocket / TCP Feed)      │
                  └───────────────┬───────────────┘
                                  │
┌───────────────────────────────┼────────────────────────────────────────┐
│ STREAMING ENGINE SERVICE      │ Ingest Gateway                         │
│                               ▼                                        │
│                 ┌───────────────────────────┐                          │
│                 │    MarketDataAdapter      │                          │
│                 └─────────────┬─────────────┘                          │
│                               │ Raw Packets                            │
│                               ▼                                        │
│                 ┌───────────────────────────┐                          │
│                 │      DataNormalizer       │                          │
│                 └─────────────┬─────────────┘                          │
│                               │ Normalized Quote                       │
│                               ▼                                        │
│                 ┌───────────────────────────┐                          │
│                 │       DataValidator       │                          │
│                 └───────┬─────────────┬─────┘                          │
│          Invalid Ticks  │             │ Valid Ticks                    │
│        ┌────────────────┘             ▼                                │
│        ▼                              ├────────────────────────┐       │
│ ┌──────────────┐                      ▼                        ▼       │
│ │ DeadLetter   │               ┌──────────────┐         ┌──────────────┐│
│ │ Queue        │               │   Tick       │         │ Event        ││
│ └──────────────┘               │   Processor  │         │ Dispatcher   ││
│                                └──────┬───────┘         └──────┬───────┘│
│                                       │                        │       │
│                                       ▼                        │       │
│                        ┌──────────────────────────────┐        │       │
│                        │      TimeframeAggregator     │        │       │
│                        │ (1s → 5s → 1m → 1h → 1D)     │        │       │
│                        └──────────────┬───────────────┘        │       │
│                                       │                        │       │
│                                       ▼                        │       │
│                        ┌──────────────────────────────┐        │       │
│                        │   DataPersistenceManager     │        │       │
│                        │   (Write buffers to DBs)     │        │       │
│                        └──────────────┬───────────────┘        │       │
│                                       │                        │       │
└───────────────────────────────────────┼────────────────────────┼───────┘
                                        │                        │
                                        ▼ Write (Batched)        ▼ Publish
                        ┌──────────────────────────────┐ ┌───────────────┐
                        │         DATABASES            │ │   EVENT BUS   │
                        │   (TimescaleDB / Redis)      │ │(Redis PubSub)│
                        └──────────────────────────────┘ └───────┬───────┘
                                                                 │
                                     ┌───────────────────────────┼──────────┐
                                     │                           │          │
                                     ▼                           ▼          ▼
                              ┌──────────────┐            ┌──────────────┐ ┌──────────────┐
                              │ Chart Engine │            │ AI Inference │ │ PaperTrading │
                              └──────────────┘            └──────────────┘ └──────────────┘
```

---

## 2. Directory & File Structure

```
trademind-streaming/
├── config/                          # Configuration parameters
│   ├── __init__.py
│   ├── settings.py                  # Environment vars, threshold values
│   └── logger_config.py             # JSON structured log definitions
│
├── src/
│   ├── __init__.py
│   ├── main.py                      # Application bootstrap & event loop init
│   │
│   ├── adapter/                     # Market Data Provider Adaptors
│   │   ├── __init__.py
│   │   ├── base_adapter.py          # Abstract Base Class for providers
│   │   ├── kite_adapter.py          # Zerodha Kite Connect Adapter implementation
│   │   └── mock_adapter.py          # Dry-run / Backtest mock data feed adapter
│   │
│   ├── connection/                  # WebSocket and Reconnection logic
│   │   ├── __init__.py
│   │   ├── auth_manager.py          # Exchange token refresh & verification
│   │   ├── connection_manager.py    # Multi-socket pool manager
│   │   ├── websocket_client.py      # Async websocket loop (ping/pong, read)
│   │   ├── heartbeat_monitor.py     # Keepalive tracker
│   │   └── reconnection_manager.py  # Exponential backoff / state restoration
│   │
│   ├── validation/                  # Data Integrity Checks
│   │   ├── __init__.py
│   │   ├── validator.py             # Rule-based validation engine
│   │   └── normalizer.py            # Mapping raw provider packets to std format
│   │
│   ├── processing/                  # Real-Time Processing & Rollups
│   │   ├── __init__.py
│   │   ├── tick_processor.py        # Duplicate detection, sequence ordering
│   │   ├── ohlc_generator.py        # In-memory OHLC constructor (high perf)
│   │   ├── aggregator.py            # High-performance timeframe bucke builder
│   │   └── snapshot_generator.py    # Sector & gainer/loser stats compiler
│   │
│   ├── bus/                         # Pub/Sub Messaging
│   │   ├── __init__.py
│   │   ├── event_dispatcher.py      # Redis Pub/Sub publisher
│   │   └── message_queue.py         # Internal memory/Redis queue (backpressure)
│   │
│   ├── db/                          # Persistence Management
│   │   ├── __init__.py
│   │   ├── persistence_manager.py   # Batched write controller
│   │   ├── timescaledb_writer.py    # Raw SQL copy & hypertable batch query
│   │   └── redis_writer.py          # Pipeline-based redis updater
│   │
│   └── monitoring/                  # Diagnostics & Performance Health
│       ├── __init__.py
│       ├── health_status.py         # HTTP /health endpoint
│       ├── metrics_collector.py     # Prometheus instrumentation exporter
│       └── latency_tracker.py       # Latency between exchange, feed, and processor
│
├── tests/                           # Unit and integration test suites
│   ├── test_adapters.py
│   ├── test_validation.py
│   ├── test_aggregation.py
│   └── test_reconnection.py
│
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 3. Technology Stack Selection

- **Runtime**: **Python 3.12** with `uvloop` (replaces default asyncio event loop with libuv, boosting networking performance by ~2-4x).
- **Asynchronous IO**: `websockets` (low-level async WS implementation) / `httpx` (async HTTP client).
- **JSON Serialization**: `orjson` (Rust-backed JSON serializer, ~10x faster than standard library).
- **Message Broker & Event Bus**: **Redis 7** (using Pub/Sub channels and Pipeline feature for high-throughput publishes).
- **Database Driver**: `asyncpg` (highly optimized PostgreSQL driver, supports fast binary bulk transfers).
- **Performance Array Calculations**: `numpy` / `pandas` (for chunk aggregation rollups).
- **Telemetry**: `prometheus_client` (exposes metrics port 8000 for Prometheus scraping).

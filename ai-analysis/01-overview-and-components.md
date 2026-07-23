# AI Technical Analysis Engine — Overview & Components

> Continuous market intelligence processor that converts raw data streams into multi-timeframe structural and semantic analytics.

---

## 1. Subsystem Architecture (Decomposed Multi-Agent Model)

Rather than processing data through a single monolithic model which is difficult to debug, the system breaks technical evaluation into 7 dedicated **Micro-Analyzer Services**. These components run calculations in parallel, feeding raw metrics to an **Evidence Aggregator**.

```
                           [ Market Data Feed ]
                        (Redis PubSub & Tick Feed)
                                    │
       ┌───────────┬────────────┬───┴───┬────────────┬───────────┐
       ▼           ▼            ▼       ▼            ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐┌───────────┐┌──────────┐┌──────────┐
│ Trend    │ │ Momentum │ │ Volatility││ Market   ││ Support  ││Indicator │
│ Analyzer │ │ Analyzer │ │ Analyzer ││ Structure ││ / Res    ││ Engine   │
│          │ │          │ │          ││ Analyzer  ││ Analyzer ││ (plugins)│
└────┬─────┘ └────┬─────┘ └────┬─────┘└─────┬─────┘└────┬─────┘└────┬─────┘
     │            │            │            │           │           │
     └────────────┼────────────┼────────────┼───────────┼───────────┘
                  │ Analyzed Indicators & Vector States
                  ▼
        ┌────────────────────────────────────────────────────────┐
        │                 Evidence Aggregator                    │
        │      (Cross-timeframe confluence consolidation)        │
        └──────────────────────────┬─────────────────────────────┘
                                   │ Unified Intelligence Payload
                                   ▼
        ┌────────────────────────────────────────────────────────┐
        │             Technical Intelligence Output              │
        │               (Redis Pub/Sub Dispatcher)       │
        └──────────────────────────┬─────────────────────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
  [ Pattern Engine ]       [ Chart Overlays ]        [ Alert Service ]
```

---

## 2. Directory & Structure

```
trademind-ai-analysis/
├── config/                          # Configurations
│   ├── settings.py                  # Weight parameters, thresholds
│   └── models_config.json           # Model paths, settings
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # Service bootstrap
│   │
│   ├── analyzers/                   # The 7 Dedicated Analyzer Services
│   │   ├── __init__.py
│   │   ├── trend_analyzer.py        # Direction, strength, reversals
│   │   ├── momentum_analyzer.py     # Pressure, acceleration, divergence
│   │   ├── volatility_analyzer.py   # ATR score, compression/expansion
│   │   ├── volume_analyzer.py       # Relative volume (RVol), bid/ask power
│   │   ├── structure_analyzer.py    # HH/HL/LH/LL, Swing peaks, BoS, ChoCH
│   │   ├── sr_analyzer.py           # S/R ranges, Order Blocks, FVGs
│   │   └── indicator_engine.py      # Plugin execution container
│   │
│   ├── indicators/                  # Indicator Plugin Library
│   │   ├── __init__.py
│   │   ├── base_indicator.py        # Abstract parent interface
│   │   ├── ema.py
│   │   ├── vwap.py
│   │   └── ... (other plugins)
│   │
│   ├── aggregator/                  # Analysis Combinator
│   │   ├── __init__.py
│   │   ├── evidence_aggregator.py   # Multi-timeframe confluence logic
│   │   └── score_calculator.py      # Quantitative evidence scoring algorithms
│   │
│   ├── queue/                       # Dispatch & Ingest Buffers
│   │   ├── __init__.py
│   │   ├── worker_pool.py           # Parallel process thread pool
│   │   └── dispatcher.py            # Pub/Sub payload router
│   │
│   └── monitoring/                  # Telemetry
│       ├── __init__.py
│       └── latency_metrics.py       # Aggregation computation timing
│
└── tests/
    ├── test_analyzers.py
    └── test_aggregator.py
```

---

## 3. High-Level Engine Process Flow

1. **Ingest**: The engine consumes normalized OHLCV bar feeds from `ts.ohlcv_*` hypertables or Redis DB 2.
2. **Scatter**: For each instrument, bar arrays are dispatched concurrently across the micro-analyzers.
3. **Analyze**: Services compute local states (e.g. `TrendAnalyzer` flags "Bullish Trend - Strong" with 90% confidence on 1h timeframe).
4. **Gather**: States are routed to the `EvidenceAggregator` where timeframe confluences are checked (e.g. 5m, 15m, 1h alignment).
5. **Output**: The unified intelligence payload is serialized and published to Redis Pub/Sub channel `intelligence:{symbol}` under 50ms total latency.

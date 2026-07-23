# Market Regime Detection Engine — Overview & Components

> Continuous statistical classifier engine that analyzes market trends, volatility expansions, liquidity depth, and macro breadth variables in parallel to broadcast structured regime states.

---

## 1. Engine Topology & Component Diagram

Rather than calculating classification states from a single complex network model, the system uses a modular **Environment Processor** architecture. Each environment service computes specialized metrics, feeding results to a central aggregator.

```
                           [ Raw Time-Series Feed ]
                     (Historical OHLCV + Real-Time ticks)
                                     │
       ┌───────────┬────────────┬────┴────┬────────────┬───────────┐
       ▼           ▼            ▼         ▼            ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐┌──────────┐┌──────────┐┌──────────┐
│ Trend    │ │Volatility│ │Liquidity ││ Market   ││ Sector   ││ Macro    │
│ Analyzer │ │ Analyzer │ │ Analyzer ││ Breadth  ││ Rotation ││ Context  │
│          │ │          │ │          ││ (A/D)    ││ (RRG)    ││          │
└────┬─────┘ └────┬─────┘ └────┬─────┘└────┬─────┘└────┬─────┘└────┬─────┘
     │            │            │           │           │           │
     └────────────┼────────────┼───────────┼───────────┼───────────┘
                  │ Environment Indicators & Vector States
                  ▼
        ┌────────────────────────────────────────────────────────┐
        │               Regime Evidence Aggregator               │
        │           (Confluence & clustering of states)          │
        └──────────────────────────┬─────────────────────────────┘
                                   │ Unified Context Elements
                                   ▼
        ┌────────────────────────────────────────────────────────┐
        │                  Transition Detector                   │
        │         (State Machine: monitors regime shifts)       │
        └──────────────────────────┬─────────────────────────────┘
                                   │ Regime Intelligence Payload
                                   ▼
        ┌────────────────────────────────────────────────────────┐
        │                  Regime Intelligence                   │
        │               (Redis Pub/Sub Dispatcher)       │
        └──────────────────────────┬─────────────────────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
[ Pattern Scanners ]      [ Decision Engine ]       [ Alert Service ]
```

---

## 2. Directory & Domain Project Structure

```
trademind-regime-engine/
├── config/                          # Configurations
│   ├── settings.py                  # Threshold limits (ADX, ATR percentiles)
│   └── regime_rules.json            # State transition rules configs
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App entrypoint
│   │
│   ├── analyzers/                   # The 6 Environment Analyzers
│   │   ├── __init__.py
│   │   ├── trend_env.py             # Strength, stability, acceleration
│   │   ├── volatility_env.py       # ATR percentiles, realized limits
│   │   ├── liquidity_env.py         # Spread quality, volume consistency
│   │   ├── breadth_env.py           # A/D line, sector indices participation
│   │   ├── rotation_env.py          # Relative strength rotation (RRG)
│   │   └── macro_env.py             # Interest rates, inflation contexts
│   │
│   ├── aggregator/                  # Context Collector
│   │   └── regime_aggregator.py     # Aggregates environmental inputs
│   │
│   ├── transition/                  # State Machine
│   │   └── transition_detector.py   # Monitors pivots (e.g. Trend -> Range)
│   │
│   ├── caching/                     # Redis interfaces
│   │   └── redis_regime.py          # Redis DB 6 caching operations
│   │
│   └── queue/                       # Event Bus handlers
│       └── publisher.py             # Publishes structured regime updates
│
└── tests/
    ├── test_analyzers.py
    └── test_transition.py
```

---

## 3. High-Level Ingestion Flow

1. **Ingest**: The engine consumes real-time tick streams and historical candle series for the watchlisted symbols.
2. **Scatter**: Market data is evaluated concurrently across the 6 environment analyzers.
3. **Aggregate**: Analyzed environment vectors are compiled into a unified market view inside the `RegimeEvidenceAggregator`.
4. **Transition Check**: The `TransitionDetector` monitors state changes (e.g. Trend -> Range, Risk-On -> Risk-Off) and assigns a transition confidence level.
5. **Publish**: The finalized regime intelligence payload is broadcast to Redis Pub/Sub channel `regime:status` in $<50$ms.

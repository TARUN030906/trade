# Historical Backtesting & Simulation Platform — Overview & Components

> Production-grade market replay framework structured like a miniature exchange, segregating data queries, strategies, and portfolio tracking to achieve high performance and exact reproducibility.

---

## 1. Miniature Exchange Simulator Topology

To keep the backtesting environment identical to the live/paper trading architecture, the platform avoids direct pipeline connections between raw datasets and strategy results. Instead, it replicates the runtime event-driven structure:

```
                  ┌──────────────────────────────┐
                  │    Historical Data Loader    │
                  │   (Ticks, OHLC, news, macro) │
                  └──────────────┬───────────────┘
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │        Replay Engine         │
                  │  (Time Controller sequences)  │
                  └──────────────┬───────────────┘
                                 │
                                 ▼ (Replayed ticks / news)
                  ┌──────────────────────────────┐
                  │       Market Event Bus       │
                  │     (Pub/Sub Broker Mock)    │
                  └──────────────┬───────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┬──────────────┐
         ▼                       ▼                       ▼              ▼
  ┌──────────────┐        ┌──────────────┐        ┌──────────────┐┌──────────────┐
  │  Strategy    │        │ AI Decision  │        │Paper Exchange││ Risk Engine  │
  │ (Indicators) │        │  (Inference) │        │  (Simulator) ││ (VaR/Draw)   │
  └──────┬───────┘        └──────┬───────┘        └──────┬───────┘└──────┬───────┘
         │                       │                       │               │
         └───────────────────────┼───────────────────────┘               │
                                 ▼ (Executions / Matches)                │
                          ┌──────────────┐                               │
                          │  Portfolio   │◄──────────────────────────────┘
                          │    Engine    │
                          └──────┬───────┘
                                 │
                                 ▼ (History tracks logs)
                          ┌──────────────┐
                          │ Performance  │
                          │  Analytics   │
                          └──────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-backtest/
├── config/                          # Simulation profiles
│   ├── settings.py                  # Database endpoints, default slippage profiles
│   └── run_config.json              # Historical window date scopes, seeds
│
├── src/
│   ├── __init__.py
│   ├── controller.py                # Main simulation runner
│   │
│   ├── loader/                      # Data ingestion
│   │   ├── __init__.py
│   │   └── data_loader.py           # Loads ticks, economic events from TimescaleDB
│   │
│   ├── replay/                      # Time and replay sequence controls
│   │   ├── __init__.py
│   │   ├── replay_engine.py         # Iterates over steps
│   │   └── time_controller.py       # Strict chronological sequencer
│   │
│   ├── strategy/                    # Strategy interfaces
│   │   ├── __init__.py
│   │   └── runner.py                # Runs rules, indicators, and AI checks
│   │
│   ├── evaluation/                  # Analytics computation
│   │   ├── __init__.py
│   │   ├── performance_analyzer.py  # Sharpe, Sortino, drawdowns calculations
│   │   └── attribution.py           # Performance by strategy, asset, regime
│   │
│   └── storage/                     # Results persistence
│       ├── __init__.py
│       └── repository.py            # Saves configurations, metrics to DB
│
└── tests/
    ├── test_replay_loops.py
    └── test_reproducibility.py
```

---

## 3. High-Level Ingestion & Lifecycle Flow

1. **Configure Simulation**: Define dates, data profiles (tick vs. bar), strategy configurations, slippage coefficients, and dataset tags.
2. **Replay Market data**: The `ReplayEngine` loads historical frames in chronological chunks and publishes them to the `MarketEventBus`.
3. **Dispatch Matches**: The Mock Exchange processes pending limit/stop orders against the replayed spreads, triggering executions.
4. **Update Portfolios**: Executions are passed to the Portfolio Engine to recalculate margins and positions incrementally.
5. **Persist Auditable Results**: Save performance metrics, trades history, configuration parameters, and random seeds to PostgreSQL database records for strategy comparisons.

# Portfolio & Position Management Engine — Overview & Components

> Production-grade portfolio management and active position accounting platform that receives match executions, applies incremental valuations, and broadcasts real-time PnL and exposure changes.

---

## 1. Incremental Portfolio Valuation Pipeline

To scale efficiently, the engine avoids recalculating the entire portfolio state upon receiving each tick stream. Instead, it utilizes an **Incremental Valuation Pipeline** that isolatively targets and computes updates:

```
                  [ Real-Time Market Tick Ingestion ]
                                  │
                                  ▼
           [ Step 1: Identify Affected Position Indices ]
                                  │
                                  ▼
         [ Step 2: Update Only Affected Positions In-Memory ]
         - Recalculate Unrealized PnL of altered entries only.
                                  │
                                  ▼
         [ Step 3: Compute Cumulative Portfolio Aggregates ]
         - Net Asset Value (NAV) = Total Cash + Sum(Positions Value).
         - Total Margin Requirements.
                                  │
                                  ▼
         [ Step 4: Publish Real-Time Portfolio Event Update ]
         - Broadcast JSON payload to Event Bus channels.
```

---

## 2. Directory & Domain Project Structure

```
trademind-portfolio-engine/
├── config/                          # Configuration parameters
│   ├── settings.py                  # Database/Redis credentials, limits
│   └── rebalancing_rules.json       # Asset class allocation weight limits
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # Application bootstrap
│   │
│   ├── account/                     # Account management
│   │   ├── __init__.py
│   │   ├── portfolio_manager.py     # Portfolio operations, templates, archives
│   │   └── cash_manager.py          # Cash tracking (available, reserved)
│   │
│   ├── position/                    # Active position metrics
│   │   ├── __init__.py
│   │   ├── position_tracker.py      # Entry cost, sell price calculations
│   │   └── query_filters.py         # Search, sector, and filter logic
│   │
│   ├── valuation/                   # Incremental metrics calculations
│   │   ├── __init__.py
│   │   ├── valuation_pipeline.py    # Incremental update orchestrator
│   │   └── pnl_calculator.py        # PnL intervals (daily, weekly, yearly)
│   │
│   ├── risk/                        # Exposure & allocation
│   │   ├── __init__.py
│   │   ├── exposure_analyzer.py     # Gross, Net, and leverage limits
│   │   └── allocation_engine.py     # Allocation percentage tracking
│   │
│   ├── snapshots/                   # Historical intervals
│   │   ├── __init__.py
│   │   └── snapshot_service.py      # Retains EOD/intraday snapshots
│   │
│   └── queue/                       # Event Bus handlers
│       ├── subscriber.py            # Receives orders & tick events
│       └── publisher.py             # Publishes portfolio & PnL updates
│
└── tests/
    ├── test_valuation_pipeline.py
    └── test_allocation_rebalance.py
```

---

## 3. Component Hierarchy Coordination Flow

The engine serves as the source of truth for portfolio balances, bridging execution outcomes and analytics engines.

```
       [ Exchange Simulator / Tick Stream ]
                       │
                       ▼ (Execution / Tick Event)
          ┌──────────────────────────┐
          │    Subscriber Dispatch   │
          └────────────┬─────────────┘
                       ▼
          ┌──────────────────────────┐
          │    Valuation Pipeline    │
          │    (Incremental runs)    │
          └──────┬─────────────┬─────┘
                 │             │
                 ▼             ▼
       ┌──────────────┐   ┌──────────────┐
       │ Pos Tracker  │   │ Cash Manager │
       └──────┬───────┘   └──────┬───────┘
              │                  │
              └────────┬─────────┘
                       ▼
          ┌──────────────────────────┐
          │    Portfolio Manager     │
          │(Aggregates updates, NAV) │
          └────────────┬─────────────┘
                       ▼
        [ Event Bus: portfolio:updates ]
```

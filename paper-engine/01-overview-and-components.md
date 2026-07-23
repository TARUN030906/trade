# Paper Trading & Exchange Simulation Engine — Overview & Components

> Production-grade sandboxed exchange matching and routing platform that simulates realistic market execution, slippage models, latency profiles, margin calls, and nightly settlements.

---

## 1. Engine Topology & Component Diagram

Rather than calling position updates directly from order trigger routines, the components follow a unidirectional, segregated chain. This allows the system to change execution logic (slippage, latency, order matching queues) without modifying core position trackers or database handlers.

```
       [ User / AI Strategy Client ]
                     │
                     ▼
      ┌─────────────────────────────┐
      │        Order Manager        │
      │   (Ingests & validates)     │
      └──────────────┬──────────────┘
                     ▼
      ┌─────────────────────────────┐
      │     Exchange Simulator      │
      │   (Order book calculations) │
      └──────────────┬──────────────┘
                     ▼
      ┌─────────────────────────────┐
      │      Execution Engine       │
      │  (Applies slippage/latency) │
      └──────────────┬──────────────┘
                     ▼
      ┌─────────────────────────────┐
      │      Position Manager       │
      │    (Entry, Exit & PnL)      │
      └──────────────┬──────────────┘
                     ▼
      ┌─────────────────────────────┐
      │      Portfolio Manager      │
      │  (Leverage, margins, cash)  │
      └──────────────┬──────────────┘
                     ▼
      ┌─────────────────────────────┐
      │      Analytics Engine       │
      │(Sharpe, drawdowns, winrate) │
      └─────────────────────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-paper-engine/
├── config/                          # Configurations
│   ├── settings.py                  # Default margin limits, execution variables
│   └── charges.json                 # Exchange fee brackets (GST, stamp duties)
│
├── src/
│   ├── __init__.py
│   ├── server.py                    # Server initiation
│   │
│   ├── order/                       # Order lifecycle
│   │   ├── __init__.py
│   │   ├── order_manager.py         # Order validator & status coordinator
│   │   └── order_validator.py       # Validates limits and margin requirements
│   │
│   ├── exchange/                    # Matching Engine Mocks
│   │   ├── __init__.py
│   │   ├── exchange_sim.py          # Simulates matching queues
│   │   └── slippage_model.py        # Computes slippage and size impact
│   │
│   ├── portfolio/                   # Portfolios, margins, positions
│   │   ├── __init__.py
│   │   ├── position_manager.py      # Entry, exit, realized PnL calculations
│   │   ├── portfolio_manager.py     # Cumulative margin and wallet balances
│   │   └── settlement.py            # Nightly corporate action/settlements
│   │
│   ├── analytics/                   # Performance monitoring
│   │   └── metrics_engine.py        # Win-rate, profit factors, Sharpe
│   │
│   ├── caching/                     # Redis caching
│   │   └── redis_portfolio.py       # Redis DB 8 cache controller
│   │
│   └── queue/                       # Event Bus handlers
│       └── publisher.py             # Publishes trades and portfolio changes
│
└── tests/
    ├── test_order_flows.py
    └── test_execution_models.py
```

---

## 3. High-Level Process Flow

1. **Submit Order**: Users submit orders to the `OrderManager` which checks if the account has enough margin before forwarding it.
2. **Simulate Exchange**: The order is placed in the `ExchangeSimulator` queue, waiting for tick streams to meet trigger criteria.
3. **Execute**: The `ExecutionEngine` applies configured latency and slippage (price degradation), marking the order as filled or partially filled.
4. **Update positions**: The `PositionManager` updates average costs and logs details to PostgreSQL tables.
5. **Update portfolios**: The `PortfolioManager` recalibrates free equity, margin usage, and real-time unrealized PnL.
6. **Track performance**: Metric calculations are continuously updated and cached in Redis DB 8 for dashboard access.

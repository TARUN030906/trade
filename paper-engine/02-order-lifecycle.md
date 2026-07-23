# Paper Trading & Exchange Simulation Engine — Order Lifecycle

> Supported asset classes, order type parameters, state machine transitions, and database schema keys.

---

## 1. Supported Assets & Order Types

The simulation engine models execution structures across five distinct asset groups:

- **NSE Stocks**: Cash equity, intra-day and delivery trades.
- **Indices**: NIFTY, BANKNIFTY, SENSEX tracking.
- **Futures & Options**: Expiry contracts, strike prices, option premiums.
- **MCX Commodities**: Crude Oil, Gold, Silver, Copper, Natural Gas (including mini options).

### Configured Order Inputs
- **Market / Limit**: Immediate fills or target exit levels.
- **Stop Loss / Stop Limit**: Trigger queues activated when price crosses safety limits.
- **Bracket Order / Cover Order**: Synthesized multi-leg structures combining primary entry with automatic targets and stop levels.
- **Time In Force**: Supports `DAY` (expires on session close) and `GTC` (Good Till Cancelled).

---

## 2. Order State Machine Transitions

Order status changes are tracked through a state machine, recording timestamps for every transition to ensure complete audit trails.

```
                  ┌───────────────────┐
                  │       Draft       │
                  └─────────┬─────────┘
                            │ submit
                            ▼
                  ┌───────────────────┐
                  │     Submitted     │
                  └─────────┬─────────┘
                            │ validate margin
                            ▼
                  ┌───────────────────┐
         ┌───────►│      Pending      ├────────┐
         │        └─────────┬─────────┘        │
         │                  │ tick match       │ reject / cancel
         │                  ▼                  ▼
    match│        ┌───────────────────┐     ┌───────────┐
    partial       │  Partially Filled │     │ Cancelled │
         │        └─────────┬─────────┘     │     /     │
         │                  │ fill complete │ Rejected  │
         │                  ▼               └───────────┘
         │        ┌───────────────────┐
         └────────┤      Filled       │
                  └─────────┬─────────┘
                            │ settlement
                            ▼
                  ┌───────────────────┐
                  │     Completed     │
                  └───────────────────┘
```

---

## 3. Order Database Schema Core Columns

Historical orders are logged in a PostgreSQL TimescaleDB table:

| Column Name | Type | Description | Example Value |
|---|---|---|---|
| `order_id` | UUID | Primary Key | `a8b2c-90234-92384` |
| `portfolio_id` | UUID | Originating virtual portfolio | `p1234-90234-92383` |
| `symbol` | VARCHAR(24) | Asset symbol | `CRUDEOIL26FEB` |
| `asset_class` | VARCHAR(16) | Target market segment | `MCX_COMMODITY` |
| `direction` | VARCHAR(8) | Order direction | `BUY` or `SELL` |
| `order_type` | VARCHAR(16) | Order execution type | `STOP_LIMIT` |
| `quantity` | DECIMAL | Total contract quantities | `100.0` |
| `limit_price` | DECIMAL | Target fill price | `6550.0` |
| `status` | VARCHAR(16) | Current state in lifecycle | `FILLED` |
| `state_timestamps`| JSONB | State change time stamps log | `{"submitted": "...", "filled": "..."}` |

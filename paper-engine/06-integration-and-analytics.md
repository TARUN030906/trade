# Paper Trading & Exchange Simulation Engine — Integration & Analytics

> Win rate Sharpe formulations, portfolio analytics indicators, Redis DB 8 cache models, and event pub/sub.

---

## 1. Quantitative Performance Analytics Engine

The `AnalyticsEngine` computes trading statistics at the close of every session:

- **Expectancy ($Exp_{trade}$)**: Mean value expected per trade:
  $$Exp_{trade} = \left( \text{WinRatio} \times \text{AvgWin} \right) - \left( \text{LossRatio} \times \text{AvgLoss} \right)$$
- **Sharpe Ratio ($SR$)**: Annualized risk-adjusted return:
  $$SR = \sqrt{252} \times \frac{\mu_{returns}}{\sigma_{returns}}$$
- **Profit Factor ($PF$)**: Ratio of gross profits to gross losses:
  $$PF = \frac{\sum \max(0, \text{PnL}_{trade})}{\sum |\min(0, \text{PnL}_{trade})|}$$
- **Drawdown Duration**: Recovery window metric tracking the total duration a portfolio remains below its previous peak equity level.

---

## 2. In-Memory Active Cache Layout (Redis DB 8)

Active portfolio states and real-time PnL are cached in **Redis DB 8 (Paper Trading Cache)**.

```
 [ Downstream Request (e.g. Dashboard) ]
                    │
                    ▼
          [ Read Redis DB 8 ]
     - key: `portfolio:active:{portfolio_id}`
                    ├─► Hit ──► Return equity & margins
                    └─► Miss ─► Query PostgreSQL + Recalculate
```

- **Key Schema**: `portfolio:active:{portfolio_id}`
- **Storage Type**: Redis Hash (`HSET`)
  - `cash_balance`: e.g. `500000.00`
  - `unrealized_pnl`: e.g. `2350.50`
  - `used_margin`: e.g. `12500.00`
  - `free_margin`: e.g. `490150.50`
  - `last_updated`: e.g. `2026-07-18T10:30:15Z`
- **Session locks**: Uses `portfolio:lock:{portfolio_id}` with a 2-second TTL during order matches to prevent race conditions from duplicate updates.

---

## 3. Event Bus Broadcaster Payload

Finished executions and portfolio changes are published to the central event manager:

- **Broadcasting Channel**: `paper:execution`
- **Output JSON Schema**:
  ```json
  {
    "execution_id": "exec_98023-2394",
    "portfolio_id": "port_90234-9238",
    "order_id": "ord_10293-92384",
    "timestamp": "2026-07-18T10:30:15Z",
    "symbol": "CRUDEOIL26FEB",
    "fill_price": 6554.20,
    "quantity": 1.0,
    "direction": "BUY",
    "slippage_bps": 1.5,
    "brokerage_fees": 20.00,
    "realized_pnl": 0.0
  }
  ```
- **Portfolio Change Channel**: `paper:portfolio`
  - Published to notify the dashboard when equity levels update significantly ($\ge 0.5\%$).

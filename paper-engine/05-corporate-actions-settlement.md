# Paper Trading & Exchange Simulation Engine — Corporate Actions & Settlement

> Expiry handling, dividend & split adjustments, and nightly EOD settlement procedures.

---

## 1. Expiry Handling for F&O & Commodities

Derivative contracts (futures, options) and commodities have strict expiry calendars. The `SettlementEngine` automates expiry matching:

```
           [ Nightly Settlement Trigger ]
                         │
                         ▼
     [ Scan Open Derivatives / Commodities Positions ]
                         │
       ┌─────────────────┴─────────────────┐
       ▼ (Contract Expired?)               ▼ (Active Contract)
  [ Close Position ]                   [ Keep open ]
  - Settlement price = Final Exchange Settlement Price (FESP)
  - Execute cash settlement
  - Log realized PnL
```

- **Options Expiry Settlement**: In-the-money (ITM) options are settled at the difference between the strike price and the final spot price. Out-of-the-money (OTM) options expire worthless ($0.0$ value).
- **Physical vs. Cash Settlement**: The engine forces cash settlement for all commodities (e.g. Crude Oil, Gold, Silver) at the expiry date, matching the mock broker's cash-settled policy.

---

## 2. Corporate Actions Adjustments

To ensure historical comparability of paper trades, corporate updates are applied to open equity positions:

### 2.1 Stock Splits
When a split occurs, the quantity increases and the average entry price decreases proportionally:

$$Q_{new} = Q_{old} \times \text{Ratio}_{split}$$

$$P_{entry\_new} = \frac{P_{entry\_old}}{\text{Ratio}_{split}}$$

### 2.2 Bonus Issues
Bonus shares are added to positions with an entry cost of $0.0$, adjusting the average entry price downward:

$$Q_{new} = Q_{old} + Q_{bonus}$$

$$P_{entry\_new} = P_{entry\_old} \times \left( \frac{Q_{old}}{Q_{new}} \right)$$

---

## 3. End-Of-Day (EOD) Settlement Process

Every day after 15:40 IST (cash market close), the settlement service runs the following procedures:

1. **Expire Day Orders**: Clears all unfilled `DAY` orders, marking them `EXPIRED`.
2. **Compute Daily MTM PnL**:
   $$\text{Daily PnL} = \text{PortfolioValue}_{today} - \text{PortfolioValue}_{yesterday}$$
3. **Execute Cash Settlement**: Deducts daily exchange transaction charges, GST, and stamp duties from the cash balance.
4. **Persist Ledger Metrics**: Saves daily closing values (Equity, Cash, Margin, Drawdown) to PostgreSQL for portfolio analytics charts.

# Portfolio & Position Management Engine — Valuation & PnL

> Real-time incremental net asset values equations, and PnL tracking intervals.

---

## 1. Incremental Portfolio Valuation Pipeline Details

To sustain latency profiles under intensive market ticks, the `ValuationPipeline` operates incrementally.

$$\text{Net Asset Value (NAV)} = \text{CashBalance} + \sum_{p \in \text{OpenPositions}} \text{PositionValue}_p$$

### Incremental Target Updates

```
 [ Market price update: Symbol S ]
                │
                ▼
  [ Identify positions targeting S ] ──► (No matching positions found? Terminate.)
                │
                ▼
  [ Update PositionValue for matching positions only ]
  - PositionValue_new = Quantity * CurrentPrice
  - DeltaValue = PositionValue_new - PositionValue_old
                │
                ▼
  [ Update Portfolio Totals ]
  - NAV_new = NAV_old + DeltaValue
                │
                ▼
  [ Publish portfolio update event ]
```

- **Execution Benefit**: The total portfolio re-evaluation is reduced from an $O(N)$ operation (where $N$ is the number of all open positions in the database) to $O(1)$ updates, significantly conserving memory and CPU cycles.

---

## 2. Multi-Interval Profit & Loss Calculations

The PnL engine breaks performance tracking down into distinct timeframes:

- **Unrealized PnL ($PnL_{unrealized}$)**: Represents paper gain/loss based on open positions:
  $$PnL_{unrealized} = \sum_{p} \left( \text{CurrentPrice}_p - \text{AverageEntry}_p \right) \times \text{Quantity}_p \times \text{DirectionMultiplier}_p$$
- **Realized PnL ($PnL_{realized}$)**: Represents locked profits/losses from completed scale-downs or full exits:
  $$PnL_{realized} = \sum_{j} \left( \text{ExitPrice}_j - \text{EntryPrice}_j \right) \times \text{Quantity}_j \times \text{DirectionMultiplier}_j - \text{Charges}_j$$
- **Periodic Snapshot Intervals**:
  - **Daily PnL**: Computed at EOD settlement relative to previous day's closing equity.
  - **Weekly / Monthly / Yearly PnL**: Rolling returns comparing current equity levels with calendar boundary snapshots stored in tables.
  - **Lifetime PnL**: Combined balance of all historically realized returns and current unrealized positions.

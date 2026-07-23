# Historical Backtesting & Simulation Platform — Execution & Portfolio Integration

> Bid/Ask queue matching systems, paper trade interface connections, slippage and latency simulations, and portfolio tracking sync loops.

---

## 1. Paper Exchange Simulation Matching Queue

During backtests, order matching is handled by the **Backtest Execution Simulator**, which queries replayed tick arrays:

```
                            [ Order Placed by Strategy ]
                                         │
                                         ▼
                            [ Ingest into Match Queue ]
                                         │
       ┌─────────────────────────────────┴─────────────────────────────────┐
       ▼ (Limit Order?)                                                    ▼ (Stop Order?)
  [ Scan Ask/Bid Tick Streams ]                                       [ Scan Trigger Crossings ]
  - BUY limit: Ask <= Limit price                                     - BUY stop: Spot >= Trigger price
  - SELL limit: Bid >= Limit price                                    - SELL stop: Spot <= Trigger price
       │                                                                   │
       └─────────────────────────────────┬─────────────────────────────────┘
                                         ▼
                             [ Apply Slippage / Latency ]
                                         │
                                         ▼
                             [ Trigger Order Fill ]
```

---

## 2. Dynamic Execution Constraints

To maintain realism, the engine adjusts execution quality based on replayed market metrics:

- **Slippage Models**: Replays the `slippage_model.py` algorithms, adding bid-ask friction and size impact adjustments relative to replayed volume bars.
- **Latency Delay Emulation**: Instead of using sleep timers (which would slow down simulations), latency is simulated using clock time shifts. The order execution event is scheduled for a future clock step:
  $$T_{fill} = T_{place} + \text{Latency}_{delay}$$
  The order is matched using price data at $T_{fill}$, replicating the impact of real network delays.
- **Liquidity Filters**: Orders are restricted to matching a maximum of $10\%$ of the replayed transaction volume in any single bar. Excess volume is rolled over to the next tick frame or partially filled.
- **Brokerage & Charges Details**: Applies standard transaction fees (brokerage, GST, exchange fees, stamp duties) to accurately reflect transaction costs in performance results.

---

## 3. Portfolio & Risk Balance Sync Loops

Once a match executes:

1. **Calculate Entry costs**: Updates average costs in the virtual ledger.
2. **Recompute Position Margins**: Verifies utilization parameters against margin rules.
3. **Update Portfolio NAV**: Updates NAV and logs values to the simulation history buffer.
4. **Trigger Risk checks**: Evaluates VaR limits and drawdown thresholds, alerting the strategy worker if a virtual margin call or risk violation is triggered.

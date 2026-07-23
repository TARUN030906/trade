# Portfolio & Position Management Engine — Account & Cash Management

> Multilingual portfolio structures, template creations, historical archiving, and cash balance lifecycle states.

---

## 1. Multi-Portfolio & Account Structure

To support complex testing setups, the engine organizes accounts into hierarchies:

```
                          [ User Account (Primary) ]
                                      │
                        ┌─────────────┴─────────────┐
                        ▼                           ▼
               [ Portfolio Group ]         [ Portfolio Group ]
                (e.g., Short-Term)          (e.g., Long-Term)
                        │                           │
                 ┌──────┴──────┐             ┌──────┴──────┐
                 ▼             ▼             ▼             ▼
            [Portfolio]   [Portfolio]   [Portfolio]   [Portfolio]
            (v_port_A)    (v_port_B)    (v_port_C)    (v_port_D)
```

- **Portfolio Templates**: Pre-configured templates with default settings (e.g. "Low Leverage Equities", "High Leverage Commodities").
- **Portfolio Archiving**: Deprecated portfolios are preserved in the DB as `ARCHIVED` status. This retains performance logs and trade history without actively querying them during live runs.

---

## 2. Cash Management Lifecycle

Virtual account cash balances are tracked under separate accounting buckets inside `CashManager`:

```
                 [ Virtual Capital Ingestion (Deposit) ]
                                   │
                                   ▼
                         [ Settled Cash Balance ]
                                   │
                ┌──────────────────┴──────────────────┐
                ▼ (Order Placed)                      ▼ (EOD Settlement Completed)
        [ Reserved Cash ]                   [ Settled Balance Updates ]
        (Locked for transaction)                      │
                │                                     ▼
                ├─► Order Filled ──► [ Pending Settlement ] ──► Settled Cash
                └─► Cancelled ─────► [ Settled Cash ] (Returned)
```

### Cash State Metrics
- **Available Cash**: Funds immediately ready to meet margin requirements for new orders.
- **Reserved Cash**: Cash locked as initial margin for pending or unfilled limit orders.
- **Settled Cash**: Cleared cash balance as of the previous trading day's settlement.
- **Pending Settlement**: Credit/debit adjustments from today's trades (cleared to Settled Cash during the nightly run).
- **Deposits/Withdrawals**: Virtual funding logs recorded under the account ledger history.

# Portfolio & Position Management Engine — Position Tracking

> Open/Closed states configurations, average entry & sell price formulas, holding periods tracking, and position search criteria.

---

## 1. Position States & Transitions

Position records transition through states as fills occur:

```
           [ Position Initialized ] (qty = 0)
                      │
                      ▼
            ┌───────────────────┐
            │   Open Position   ├────────┐
            └─────────┬─────────┘        │
                      │ qty = 0          │ direction changes
                      ▼                  ▼
            ┌───────────────────┐     ┌───────────────────┐
            │  Closed Position  │     │ Reversed Position │
            └───────────────────┘     └───────────────────┘
```

- **Open**: Active trades with quantity $>0$.
- **Closed**: Completed trades with quantity $==0$ (realized PnL is locked).
- **Reversed**: Direction flips from long to short (or vice versa). The executor splits this into a closure of the previous position and an opening of the new position.

---

## 2. Average Price & Holding Period Calculations

### 2.1 Average Entry Price ($P_{entry\_avg}$)
Calculated incrementally using a weighted average when increasing exposure:

$$P_{entry\_avg} = \frac{\left( Q_{current} \times P_{entry\_current} \right) + \left( Q_{add} \times P_{add} \right)}{Q_{current} + Q_{add}}$$

- **Note**: Average entry price remains static when decreasing exposure (selling long or buying back short); the difference realization updates realized PnL.

### 2.2 Average Sell Price ($P_{sell\_avg}$)
Weighted average price computed exclusively for closed options and short/long target exits:

$$P_{sell\_avg} = \frac{\sum \left( Q_{exit} \times P_{exit} \right)}{\sum Q_{exit}}$$

### 2.3 Holding Period ($HP$)
Calculated in seconds from the first fill timestamp ($T_{start}$) to exit ($T_{end}$):

$$HP = T_{end} - T_{start}$$

---

## 3. Position Search & Filtering Schemes

To handle active books with thousands of live positions, the position manager supports structured query layouts:

- **Filter parameters**:
  - **Asset Class**: Equity, Index, Futures, Options, MCX Commodity.
  - **Sector**: Banking, IT, Pharma, Energy, Metals.
  - **Status**: `OPEN`, `CLOSED`, `LIQUIDATED`.
  - **Strategy**: Specific tag identifiers linked to execution signals (e.g. `rsi_divergence_v2`).
- **Index Optimization**: DB keys utilize indexes on `(portfolio_id, status, symbol)` and `(portfolio_id, strategy_tag)` to keep query response times under $10$ms.

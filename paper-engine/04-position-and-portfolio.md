# Paper Trading & Exchange Simulation Engine — Position & Portfolio

> Margin calculation logic, free/used leverage metrics, position tracking object schemas, and portfolio valuation calculations.

---

## 1. Margin & Leverage Accounting Models

The `PortfolioManager` monitors capital allocation in real time, preventing traders from accumulating excessive leverage.

### Available/Used/Free Margin Calculations

$$\text{Total Margin Equity} = \text{CashBalance} + \text{UnrealizedPnL}$$

$$\text{Used Margin} = \sum_{p \in \text{OpenPositions}} (\text{Quantity}_p \times \text{EntryPrice}_p \times \text{MarginRequirement}_p)$$

$$\text{Free Margin} = \text{Total Margin Equity} - \text{Used Margin}$$

- **Margin Utilization Ratio ($MU_{ratio}$)**:
  $$MU_{ratio} = \frac{UsedMargin}{TotalMarginEquity} \times 100$$
- **Margin Call Trigger**: If $MU_{ratio}$ reaches $100\%$ (Free Margin drops to $\le 0$), the engine alerts the strategy worker. If $MU_{ratio}$ reaches $115\%$ (Margin Maintenance Limit), the engine initiates a **liquidation cleanup run**, closing positions in the portfolio until $MU_{ratio} \le 80\%$.

---

## 2. Active Position Registry Schema

Every execution updates the active position registry inside PostgreSQL.

### Position Data Fields Struct
```json
{
  "position_id": "pos_908234-92384-2394",
  "symbol": "NIFTY26FEB22000CE",
  "direction": "BUY",
  "quantity": 150.0,
  "average_entry_price": 142.25,
  "current_price": 156.40,
  "unrealized_pnl": 2122.50,
  "realized_pnl": 0.0,
  "margin_requirement_pct": 20.0,
  "used_margin": 4267.50,
  "holding_period_seconds": 3600
}
```

---

## 3. Real-Time Portfolio Valuations

Every price update triggers an incremental update of the portfolio's stats:

1. **Calculate positions PnL**:
   $$\text{UnrealizedPnL} = \sum_{p} (\text{CurrentPrice}_p - \text{AverageEntryPrice}_p) \times \text{Quantity}_p \times \text{DirectionMultiplier}$$
2. **Re-evaluate portfolio equity**:
   $$\text{PortfolioValue} = \text{CashBalance} + \text{UnrealizedPnL}$$
3. **Log drawdown values**:
   $$\text{PeakValue} = \max(\text{PeakValue}, \text{PortfolioValue})$$
   $$\text{Drawdown} = \frac{\text{PeakValue} - \text{PortfolioValue}}{\text{PeakValue}} \times 100$$

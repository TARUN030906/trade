# Portfolio & Position Management Engine — Exposure & Allocation

> Gross and Net exposure calculations, leverage ratios, asset class allocations, and rebalancing deviation detection.

---

## 1. Multi-Dimensional Exposure Analytics

The `ExposureAnalyzer` evaluates risk parameters across multiple dimensions:

### 1.1 Gross & Net Exposure Formulas

$$\text{Gross Exposure} = \sum_{p \in \text{OpenPositions}} |\text{Quantity}_p \times \text{CurrentPrice}_p|$$

$$\text{Net Exposure} = \sum_{p \in \text{OpenPositions}} \left( \text{Quantity}_p \times \text{CurrentPrice}_p \times \text{DirectionMultiplier}_p \right)$$

- **DirectionMultiplier**: $+1$ for $LONG$, $-1$ for $SHORT$.
- **Leverage Ratio ($L_{ratio}$)**:
  $$L_{ratio} = \frac{GrossExposure}{TotalEquity}$$

### 1.2 Segment Exposure Breakdowns
- **Sector Exposure**: Aggregates value by underlying sector category (e.g. Banking, IT).
- **Instrument Exposure**: Tracks concentration in specific tickers (e.g. NIFTY futures vs. NIFTY options).
- **Directional Exposure**: Separates total Gross Exposure into Long ($LONG_{exposure}$) and Short ($SHORT_{exposure}$) buckets.

---

## 2. Asset Allocation & Rebalancing Rules

The engine tracks investment weights across Stocks, Futures, Options, and Commodities.

```
       [ Core Allocations ]
                 │
                 ▼
  ┌────────────────────────────────────────────────────────┐
  │ Stock: 40% | Futures: 30% | Options: 10% | Cash: 20%   │
  └────────────────────────────────────────────────────────┘
                 │
                 ▼  (Market ticks alter weights)
  ┌────────────────────────────────────────────────────────┐
  │ Stock: 48% | Futures: 25% | Options: 12% | Cash: 15%   │
  └────────────────────────────────────────────────────────┘
                 │
                 ▼  (Deviation Detection: Stock Dev > 5%)
  [ Suggested Rebalancing Alert Generated ]
```

### Allocation Weights
- **Asset Weight ($W_{asset}$)**:
  $$W_{asset} = \frac{\text{Current Asset Market Value}}{\text{PortfolioValue}}$$

### Deviation Detection ($D_{check}$)
Checks if current weights deviate from user targets by more than the configured threshold (e.g., $5.0\%$):

$$|W_{asset\_current} - W_{asset\_target}| \ge \text{Threshold}_{deviation}$$

If deviation is detected, the engine generates a rebalancing alert with suggested target adjustments, publishing it to the dashboard.

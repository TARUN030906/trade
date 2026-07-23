# Performance Analytics & Research Dashboard — Benchmark & Attribution

> Performance attribution calculations, relative return indices, and benchmark tracking analytics.

---

## 1. Relative Performance Benchmark Comparison

The `BenchmarkComparisonEngine` evaluates portfolio performance relative to index baselines (e.g. NIFTY 50, SENSEX):

- **Relative Return ($R_{relative}$)**:
  $$R_{relative} = R_{portfolio} - R_{benchmark}$$
- **Beta ($\beta$)**: Measure of systemic sensitivity:
  $$\beta = \frac{\text{Covariance}(R_p, R_b)}{\text{Variance}(R_b)}$$
- **Alpha ($\alpha$)**: Excess return generated relative to benchmark risk:
  $$\alpha = R_p - \left( R_f + \beta \times \left( R_b - R_f \right) \right)$$
  Where $R_f$ represents the risk-free return rate.

---

## 2. Performance Attribution Calculations

The `AttributionEngine` decomposes overall returns to isolate performance drivers:

```
            [ Strategy Performance Contribution ]
                              │
       ┌──────────────────────┼──────────────────────┐
       ▼ (Asset Class)        ▼ (Regime)             ▼ (Logic)
  [ Equity vs Futures ]    [ Trend vs Rang ]   [ Strategy Tags ]
  - Equity: +12.4%         - Bull Trend: +14%  - TrendFollow: +18.5%
  - Futures: -2.1%         - Range: -4.5%      - RSI_Reversal: -6.2%
```

### Attribution Score Formulas
- **Market Regime Attribution ($Att_{regime}$)**:
  $$Att_{regime} = \frac{\sum_{t \in \text{Regime}} \text{PnL}_t}{\text{Total Portfolio Returns}}$$
- **Confidence Calibration Score ($Att_{confidence}$)**:
  Assess return contributions grouped by the decision confidence score of the generating model (e.g., comparing returns of trades with $>85\%$ model confidence vs. $<50\%$).
- **Success vs. Failure Analysis**: Groups failed trades by:
  - Pattern type (e.g. head-and-shoulders, flag).
  - Volatility shifts.
  - Expiry days.
  - Sector correlations.

# Historical Backtesting & Simulation Platform — Performance & Attribution

> Performance metric formulas (CAGR, drawdown curves, Sortino, Calmar), and performance attribution calculations.

---

## 1. Quantitative Performance Metrics

The `PerformanceAnalyzer` calculates strategy performance based on simulation results:

- **Net Return ($R_{net}$)**:
  $$R_{net} = \frac{\text{Equity}_{final} - \text{Equity}_{initial}}{\text{Equity}_{initial}}$$
- **Sortino Ratio ($SR_{sortino}$)**: Risk-adjusted return using downside volatility:
  $$SR_{sortino} = \frac{R_p - R_f}{\sigma_d}$$
  Where $\sigma_d$ is the standard deviation of negative asset returns.
- **Calmar Ratio ($CR$)**: Return relative to maximum drawdown:
  $$CR = \frac{\text{Annualized Return}}{\text{Maximum Drawdown}}$$
- **Expectancy ($Exp_{trade}$)**: Mean value expected per trade:
  $$Exp_{trade} = \left( \text{WinRate} \times \text{AvgWin} \right) - \left( \text{LossRate} \times \text{AvgLoss} \right)$$
- **Max Drawdown ($MDD$)**: Largest peak-to-trough drop in equity:
  $$MDD = \max_{\tau \le t} \left( \frac{\text{Equity}_{\tau} - \text{Equity}_t}{\text{Equity}_{\tau}} \right)$$

---

## 2. Performance Attribution Calculations

To explain *why* a strategy succeeded or failed, the `AttributionEngine` breaks returns down across multiple dimensions:

```
                  [ Total Simulation Strategy Returns ]
                                    │
       ┌────────────────────────────┼────────────────────────────┐
       ▼ (By Asset)                 ▼ (By Regime)                ▼ (By Strategy)
  [ Contribution by Ticker ]   [ Contribution by Regime ]   [ Contribution by Logic ]
  - NIFTY FUT: +14.5%          - Bull Trend: +22.0%         - RSI Mean Reversion: -4.2%
  - RELIANCE Option: -2.3%     - Sideways range: -7.5%      - Trend Following Vol: +18.5%
```

- **Attribution Ratio ($A_{ratio}$)**:
  $$A_{ratio} = \frac{\sum \text{PnL}_{category}}{\text{Total Portfolio Returns}}$$
- **Winning Factors Indicator**: Analyzes the characteristics of the best trades (e.g. entry time, volatility level) to identify optimal trading conditions.
- **Losing Factors Indicator**: Analyzes the worst trades to highlight areas of vulnerability.
- **Regime Alignment Check**: Compares performance against regime tags (e.g., Bull, Bear, Range) to assess regime-specific strategy alignment.

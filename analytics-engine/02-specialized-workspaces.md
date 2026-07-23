# Performance Analytics & Research Dashboard — Specialized Workspaces

> Data specifications and dashboard widgets schema layout configurations for Portfolio, Strategy, Risk, and AI Evaluation workspaces.

---

## 1. Portfolio Workspace
The **Portfolio Workspace** tracks overall account performance and asset allocations:

- **Portfolio Value Timeline**: Historical Net Asset Value (NAV) curve.
- **Equity Curve vs. Cash Curve**: Visualizes active capital deployment relative to cash reserves.
- **Allocation History**: Historical breakdown of capital allocation across Stocks, Futures, Options, and Commodities.
- **Drawdown & PnL Timeline**: Interactive charts tracking daily drawdowns and rolling profit/loss.

---

## 2. Strategy Workspace
The **Strategy Workspace** provides performance breakdowns for individual trading algorithms:

- **Win/Loss Rates**: Replayed trade distributions showing win rates, average win, and average loss.
- **Signal Frequency**: Tracks signal counts per day to detect over-trading or signal decay.
- **Regime Performance Metrics**: Evaluates strategy performance under different market regimes (e.g. Bull Trend vs Volatile Range) to identify optimal conditions.
- **Timeframe & Instrument Performance**: Compares performance across timeframes (15m, 1h, Daily) and tickers/symbols.

---

## 3. Risk Workspace
The **Risk Workspace** monitors systemic portfolio vulnerabilities:

- **Maximum/Current Drawdowns**: Tracks current equity drawdowns relative to historical peaks.
- **Value at Risk (VaR) & CVaR**: Visualizes tail risk thresholds ($95\%$ confidence level).
- **Portfolio Volatility (Sharpe, Sortino, Calmar)**: Annualized risk-adjusted performance metrics.
- **Portfolio Heat & Concentration**: Highlights exposure concentrations across instruments, sectors, and asset classes.

---

## 4. AI Evaluation Workspace
The **AI Evaluation Workspace** assesses the predictive accuracy and confidence calibration of our machine learning models:

- **Confidence Calibration Curves**: Compares predicted transition probability confidence ($C_{pred}$) against actual historical outcomes ($O_{actual}$):
  $$E_{calibration} = |C_{pred} - O_{actual}|$$
- **Prediction Accuracy Timeline**: Rolling tracking of model classification metrics (Precision, Recall, F1-score).
- **Decision Confidence Distributions**: Histograms showing predicted probability density profiles.
- **Model Version Benchmarking**: Side-by-side performance comparisons of different model releases.

---

## 5. UI Widget Configurations

Each workspace visualizes data using dynamic UI widgets defined in JSON layouts:

```json
{
  "widget_id": "wid_equity_curve_01",
  "workspace": "PORTFOLIO",
  "widget_type": "LINE_CHART",
  "title": "Equity Curve & Cash Drawdowns",
  "default_timeframe": "30D",
  "data_series": [
    {"source": "timescaledb", "key": "portfolio_equity", "color": "#00FF66"},
    {"source": "timescaledb", "key": "cash_balance", "color": "#808080"}
  ],
  "y_axis_formatting": "CURRENCY_USD",
  "refresh_rate_sec": 60
}
```
---

## 6. Workspace Navigation Flows

Users can filter all workspaces using unified global components, enabling immediate drill-down analysis of portfolios by:
- Date Range
- Strategy Tag
- Market Regime status
- Asset Class configuration

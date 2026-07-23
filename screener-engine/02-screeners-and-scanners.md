# Market Screener & Intelligent Alert Platform — Screeners & Scanners

> Predefined technical screeners, real-time scanning rule triggers, and custom screen configurations.

---

## 1. Market Screeners (Static & EOD Scans)

The `MarketScreener` compiles list metrics to discover candidate instruments across symbols catalogs:

- **Top Gainers / Losers**: Instruments showing the largest percentage price shifts relative to previous close.
- **Volume & Price Breakouts**: Highlights stocks matching:
  $$\text{Volume}_{current} > \text{Average Volume}_{20\text{-day}} \times 2.5 \quad \text{and} \quad \text{Price}_{current} > \max(\text{High}_{20\text{-day}})$$
- **Gap Ups / Gap Downs**: Identifies stocks opening outside the previous day's high/low ranges.
- **Historical New Highs/Lows**: Flags contracts touching new 52-week highs or 52-week lows.
- **Derivatives Highlights**: Highlights stocks with significant Call/Put Open Interest changes, high PCR ratios, or elevated Implied Volatility ($IV_{rank} > 80$).

---

## 2. Real-Time Scanners (Intraday Streaming Events)

The `RealTimeScanner` continuously processes incoming tick streams to flag instant market events:

- **Intraday Breakout & Breakdown crossings**: Triggered when spot crossings move beyond support/resistance zones or pivots.
- **Trend Reversals**: Detects reversals using moving average crossings (e.g. EMA crossovers) or RSI extreme reversals.
- **Volume Spikes alert**: Flags cases where trade volume over a 1-minute window exceeds $4$ standard deviations ($4\sigma$) from the rolling mean.
- **Open Interest Concentration Shifts**: Flags rapid positioning changes on options strikes.
- **Technical Pattern Triggers**: Integrates with the Pattern Detector to flag matching patterns (e.g. Double Bottom, Doji).
- **Sentiment & Risk Alert Triggers**: Flags news sentiment crossings or margin limit breaches.

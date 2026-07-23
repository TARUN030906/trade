# Market Regime Detection Engine — Evidence Aggregators

> Context consolidation pipelines, classification matrix mapping, and parameter weighting.

---

## 1. Aggregator Pipeline Design

The `RegimeEvidenceAggregator` consolidates output vectors from the 6 environment analyzers (Trend, Volatility, Liquidity, Breadth, Sector, Macro). It runs as an asynchronous pipeline that aligns timestamps across environments to output a unified market context block.

```
┌────────────────────────────────────────────────────────┐
│               ENVIRONMENT ANALYZERS                    │
│   (Trend, Volatility, Liquidity, Breadth, Sector, Macro)│
└──────────────────────────┬─────────────────────────────┘
                           │ Raw Environmental Outputs
                           ▼
┌────────────────────────────────────────────────────────┐
│                   Evidence Aggregator                  │
│       (Normalizes vectors and cleans timestamps)       │
└──────────────────────────┬─────────────────────────────┘
                           │ Aligned Data Matrix
                           ▼
┌────────────────────────────────────────────────────────┐
│                Regime Classifier Matrix                │
│       (Determines dominant environment state)          │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
             Consolidated Aggregated Regime
```

---

## 2. Quantitative Classification Matrix

The aggregator evaluates active inputs against a weighted classification matrix to determine the dominant market environment.

| Environmental Metric | Condition | Classification Vote | Assigned Weight |
|---|---|---|---|
| **Trend Strength** ($ADX$) | $ADX \ge 25.0$ and $R^2 \ge 0.60$ | `TREND_STRONG` | `0.30` |
| **Trend Stability** ($R^2$) | $ADX < 20.0$ and $R^2 < 0.30$ | `SIDEWAYS_CONSOLIDATION` | `0.30` |
| **Volatility Compression** | $BB_{Width} < KC_{Width}$ | `COMPRESSION` | `0.20` |
| **Relative Volatility** | $ATR_{14} \ge 1.5 \times ATR_{200}$ | `EXPANSION_HIGH_VOL` | `0.20` |
| **Liquidity bps Spread** | $S_{quality} > 15.0$ bps | `LOW_LIQUIDITY_DANGER` | `0.10` |
| **Market Index Breadth** | $\text{Participation} < 30.0\%$ | `BEARISH_BREADTH` | `0.10` |

---

## 3. Regime Determination Model

The dominant regime is computed as the classification that gathers the highest cumulative weight score:

$$\text{Regime Score}_{k} = \sum_{j} (\text{IndicatorState}_{j, k} \times \text{Weight}_{j})$$

- **State Classification Output**:
  - **`STRONG_BULL_TREND`**: Bullish trend indicators are dominant ($TrendState = \text{Bullish}$, $ADX \ge 30.0$, $R^2 \ge 0.70$).
  - **`MEAN_REVERSION_RANGE`**: Sideways trend indicators are dominant ($TrendState = \text{Sideways}$, $ADX < 20.0$, ATR remains flat, price oscillates near POC).
  - **`HIGH_VOLATILITY_EXPANSION`**: Realized volatility spikes with expanding Bollinger Bands.

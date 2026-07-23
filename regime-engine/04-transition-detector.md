# Market Regime Detection Engine — Transition Detector

> State machine transition workflows, breakout shift triggers, and transition confidence metrics.

---

## 1. Regime State Machine Topology

The `TransitionDetector` monitors real-time changes in the dominant market environment, mapping transitions as systematic state changes.

```
       ┌─────────────────┐  Breakout (ADX > 25, Vol Expansion)  ┌─────────────────┐
       │                 ├─────────────────────────────────────►│                 │
       │  MEAN_REVERSION │                                      │   STRONG_TREND  │
       │     (Range)     │◄─────────────────────────────────────┤  (Bull / Bear)  │
       └────────┬────────┘     Exhaustion (ADX < 20, Flat ATR)   └────────┬────────┘
                │                                                         │
                │ Volatility Squeeze (BBW < KCW)                          │ Reversal
                ▼                                                         ▼
       ┌─────────────────┐                                      ┌─────────────────┐
       │   COMPRESSION   │─────────────────────────────────────►│   RISK-OFF      │
       │    (Squeeze)    │   Breakout Expansion (ATR Spikes)    │  (Panic Liquid) │
       └─────────────────┘                                      └─────────────────┘
```

---

## 2. Key Transition Rules

### 2.1 Trend $\rightarrow$ Range Consolidation
- **Trigger**: The 14-period ADX falls below $20.0$ and the slope of the 200 EMA flattens, while the Volume Consistency index drops.
- **Action**: Transition status registers **`TREND_TO_RANGE`**. The engine updates target indicators to favor oscillator strategies (e.g. RSI, Stochastic) and flags Bollinger Band reversals.

### 2.2 Range $\rightarrow$ Trend Breakout
- **Trigger**: Bollinger Band Width expands rapidly ($R_{vol} \ge 1.5$) while price closes outside of the 20-period range boundaries.
- **Action**: Transition status registers **`RANGE_TO_BOS`**. The engine signals trend-following algorithms to activate.

### 2.3 Compression $\rightarrow$ Volatility Expansion
- **Trigger**: Bollinger Band Width rises above the Keltner Channel boundaries on a volume spike ($RVol \ge 2.0$).
- **Action**: Transition status registers **`COMPRESSION_TO_EXPANSION`**.

---

## 3. Transition Confidence Model

The system assigns a **Transition Confidence** score ($TC_{score}$) indicating the probability of a genuine regime shift:

$$TC_{score} = \text{Norm}\left( 0.40 \cdot S_{vol\_expansion} + 0.35 \cdot S_{breakout\_momentum} + 0.25 \cdot S_{order\_book\_imbalance} \right)$$

- **Volatility Expansion ($S_{vol\_expansion}$)**: Measures rate of change of annualized volatility:
  $$S_{vol\_expansion} = \max\left(0, 1 - \frac{ATR_{200}}{ATR_{14}}\right) \times 100$$
- **Breakout Momentum ($S_{breakout\_momentum}$)**: Standard RSI level relative to overbought/oversold boundaries.
- **Order Book Imbalance ($S_{order\_book\_imbalance}$)**: Evaluates bid-ask imbalance ratios near breakout levels.
- **Risk Context**: If a breakout occurs on low transition confidence, the detector flags it as a **FALSE_BREAKOUT_ALERT**, warning of possible traps.

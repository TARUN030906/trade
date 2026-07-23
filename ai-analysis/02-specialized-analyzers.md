# AI Technical Analysis Engine — Specialized Analyzers

> In-depth functional blueprints and calculations for the 6 specialized system analyzer modules.

---

## 1. Trend Analyzer (`TrendAnalyzer`)

Evaluates the directional trajectory of an instrument. It categorizes price paths into structures, scoring trends by consistency.

```
       [ Candlestick Array ]
                 │
                 ├─► Calculate Moving Averages (EMA 20, 50, 200)
                 ├─► Calculate ADX (Average Directional Index)
                 │
                 ▼
     ┌───────────────────────┐
     │    TrendClassifier    │
     └───────────┬───────────┘
                 ├─► Bullish (Price > EMA 20 > EMA 50 > EMA 200)
                 ├─► Bearish (Price < EMA 20 < EMA 50 < EMA 200)
                 └─► Sideways (EMAs cluster / flat ADX < 20)
```

- **Output Flags**:
  - `trend_state`: `BULLISH` | `BEARISH` | `SIDEWAYS`
  - `trend_strength`: `STRONG` (ADX $\ge 25$) | `WEAK` (ADX $< 20$) | `EXTREME` (ADX $\ge 40$)
  - `trend_dynamic`: `REVERSAL_BULLISH` (EMA 20 crosses above EMA 50) | `EXHAUSTION` (Stochastic overbought + price far from EMA 20) | `CONTINUATION` (Bull flag breakout confirmation)
- **Trend Confidence Score**: Computed as the normalized distance between the close price and the EMA 200:
  $$\text{Confidence} = \max\left(0, 1 - \frac{|Close - EMA_{200}|}{EMA_{200} \cdot 0.1}\right) \times 100$$

---

## 2. Momentum Analyzer (`MomentumAnalyzer`)

Measures velocity transformations, highlighting divergence setups between price action and momentum oscillators.

- **Calculations**:
  - **Acceleration / Deceleration**: Rate of change of the MACD Histogram over a rolling 3-period window.
  - **Buying / Selling Pressure**:
    $$\text{Buying Pressure} = \frac{Close - Low}{High - Low}, \quad \text{Selling Pressure} = \frac{High - Close}{High - Low}$$
- **Momentum Divergence Detection**:
  - **Regular Bullish**: Price records a Lower Low ($LL$) while RSI records a Higher Low ($HL$).
  - **Regular Bearish**: Price records a Higher High ($HH$) while RSI records a Lower High ($LH$).
- **Momentum Score**: Normalized score `0` (extreme selling momentum) to `100` (extreme buying momentum) based on Stochastic RSI and ROC (Rate of Change).

---

## 3. Volatility Analyzer (`VolatilityAnalyzer`)

Evaluates price range expansions and contractions, spotting breakout entries.

- **Market States**:
  - **Compression (Squeeze)**: Bollinger Band Width falls below the 20-period historical 10th percentile. Signals imminent expansion (breakout setups).
  - **Expansion**: Bollinger Bands expand rapidly with ATR rising above its 14-period SMA by $\ge 1.5$x.
- **Volatility Score**: Standard score normalized between `0` (ultra-flat consolidation) and `100` (highly volatile swing).

---

## 4. Volume Analyzer (`VolumeAnalyzer`)

Examines the institutional validity of price trends.

- **Relative Volume (RVol)**: Ratio of current bar volume to the 20-day average volume at the same hour of day:
  $$RVol = \frac{Volume_{Current}}{Volume_{Average\_Time}}$$
  - *An $RVol > 2.5$ flags institutional interest (Volume Spike).*
- **Volume Confirmation**: Returns `CONFIRMED` if a price expansion occurs on high RVol, else issues a `DIVERGENCE` warning (flat market breakout on dry volume).

---

## 5. Market Structure Analyzer (`StructureAnalyzer`)

Tracks macro and micro market frameworks, plotting structural transitions.

```
       HH (Higher High)
       /\           HH
      /  \  HL     /\
     /    \/  \   /  \
    /      HL  \ /    \
   /            v      \
  /                     \
 /                       \
v                         \
                           \  LH (Lower High)
                            \/  \  LH
                             \   \/  \
                              \  LL   \
                               v       v LL (Lower Low)
```

- **Structural Events**:
  - **Swing High/Low Identification**: Swing High is defined when a bar's high is higher than the high of the $N$ bars before and after it (default $N=5$).
  - **Break of Structure (BoS)**: Price breaks above a previous swing high in a bullish trend, or below a previous swing low in a bearish trend, signaling trend continuation.
  - **Change of Character (ChoCH)**: Price breaks past the *opposite* structural swing low/high, signaling a possible major trend reversal.

---

## 6. Support/Resistance & Zone Analyzer (`SRAnalyzer`)

Identifies order book zones and value gaps.

- **Order Blocks (Supply/Demand Zones)**: Identifies massive institutional footprint zones:
  - **Demand Block**: The last bearish candle before a strong, sudden upward price impulse that breaks structural highs.
  - **Supply Block**: The last bullish candle before a strong, sudden downward price drop that breaks structural lows.
- **Fair Value Gaps (FVG)**: Identifies three-candle price imbalances where buying or selling pressure is so intense that the wicks do not overlap:
  - **Bullish FVG**: $Low_{Candle\_3} > High_{Candle\_1}$. The empty gap space $[High_{Candle\_1}, Low_{Candle\_3}]$ represents a high-probability liquidity retest zone.
- **Zone Strength**: Measured by the number of times price has tested a zone bounds without breaking it.
- **Zone Freshness**: Returns `FRESH` if price has not returned to touch the zone limit since creation, else returns `MITIGATED` (weakened zone).

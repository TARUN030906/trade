# Pattern Recognition Engine — Specialized Scanners

> Mathematical design models and logical algorithms for candlestick, chart shape, breakout, and structural scanner services.

---

## 1. Candlestick Detector (`CandlestickDetector`)

Candlesticks represent price actions. The detector evaluates price characteristics (e.g. wick size, body size, direction) on a single candle or a group of candles relative to a rolling window (default 20 candles).

```
  Doji: Body is tiny      Hammer: Lower wick is long   Bullish Engulfing:
      High                  High                         High         High
       │                     │                            │            │
   ┌───┴───┐                 ├─┤ Body                     │  ┌───┐     │  ┌───┐
   └───┬───┘ Body            │ │                          │  │   │     │  │   │ Body 2
       │                     │ │ Body                     │  │   │     │  │   │ engulfs
      Low                   Low                           │  └───┘     │  └───┘ Body 1
                                                          │            │
                                                         Low          Low
```

### Definitions & Code Formulas
Let $O, H, L, C$ define Open, High, Low, Close.
- $Body = |C - O|$
- $UpperWick = H - \max(O, C)$
- $LowerWick = \min(O, C) - L$
- $Range = H - L$
- $AverageBody_{20} = \text{SMA}(Body, 20)$

#### Pattern Logic Mapping:
1. **Doji**:
   $$Body \le Range \times 0.05$$
2. **Hammer**:
   $$LowerWick \ge Body \times 2.0 \quad \text{and} \quad UpperWick \le Range \times 0.10 \quad \text{and} \quad \text{Trend} = \text{Down}$$
3. **Shooting Star**:
   $$UpperWick \ge Body \times 2.0 \quad \text{and} \quad LowerWick \le Range \times 0.10 \quad \text{and} \quad \text{Trend} = \text{Up}$$
4. **Bullish Engulfing**:
   $$C_{t-1} < O_{t-1} \quad \text{and} \quad C_t > O_t \quad \text{and} \quad C_t > O_{t-1} \quad \text{and} \quad O_t < C_{t-1}$$
5. **Morning Star**: Three-candle formulation:
   - Candle $t-2$: Long bearish candle ($Body \ge AverageBody_{20} \times 1.2$).
   - Candle $t-1$: Small body candle ($Body \le AverageBody_{20} \times 0.5$).
   - Candle $t$: Long bullish candle ($C_t > (O_{t-2} + C_{t-2})/2$).

---

## 2. Chart Pattern Detector (`ChartPatternDetector`)

Uses line segmentation and vector pivot checks to identify macro geometric shapes.

```
 Ascending Triangle (Res is flat, Support rises)
              Swing High 1          Swing High 2
   (Resistance) ────●──────────────────●────
                   / \                / \
                  /   \              /   \
                 /     \   ●        /     \
                /       \ / \      /       \
               ●─────────●   \    ●─────────●
         Swing Low 1   Swing Low 2  Swing Low 3
```

- **Algorithms**:
  - **Pivots Array**: Select the last 10 swing highs ($SH$) and swing lows ($SL$) from the `StructureDetector`.
  - **Double Top**: Evaluates if the last two swing highs are within $0.15\%$ price divergence:
    $$\frac{|SH_1 - SH_2|}{\max(SH_1, SH_2)} \le 0.0015$$
    *And if price falls below the intervening swing low value (Neckline Breakout).*
  - **Ascending Triangle**: Fit a linear regression line through the last 3-4 swing highs (flat slope $\approx 0$) and a regression line through the last 3-4 swing lows (positive rising slope). The lines converge toward an apex intersection point.
  - **Head and Shoulders (H&S)**: Looks for three consecutive swing highs: $SH_1$ (Left Shoulder), $SH_2$ (Head), and $SH_3$ (Right Shoulder) such that:
    $$SH_2 > SH_1 \quad \text{and} \quad SH_2 > SH_3 \quad \text{and} \quad |SH_1 - SH_3| < \min(SH_1, SH_3) \times 0.015$$

---

## 3. Breakout Detector (`BreakoutDetector`)

Monitors interactions between price action and key structural levels (Support, Resistance, Trendlines, Range bounds).

- **Range / Channel Breakout**:
  - Price closing outside of a defined horizontal range ($H_{range}$ or $L_{range}$) over a minimum 10-bar accumulation consolidation.
- **Volume Confirmation**:
  - A breakout triggers **CONFIRMED** if the current bar volume exceeds the 20-period average volume by $2.0$x ($RVol \ge 2.0$).
- **False Breakout (Bull/Bear Trap)**:
  - Price moves past a key level (e.g. breaks above resistance by $>0.1\%$) but reverses and closes *inside* the range boundaries on the very next bar, on declining volume.
- **Retest**:
  - After a validated breakout, price swings back to pull back and touch the broken level (which now acts as the opposite support/resistance polarity) and recovers back in the breakout direction.

---

## 4. Market Structure Detector (`StructureDetector`)

Computes swing pivots and marks shifts in trend dynamics.

- **Swing Identification**: Detects local structural extrema within a rolling window:
  - **Swing High**: $High_t > High_{t \pm i}$ for all $i \in [1, 5]$.
  - **Swing Low**: $Low_t < Low_{t \pm i}$ for all $i \in [1, 5]$.
- **Break of Structure (BoS)**: Price records a close above the most recent Swing High in an uptrend, creating a new Higher High ($HH$).
- **Change of Character (ChoCH)**: In a bullish market structure, if price declines and marks a candle close below the last validated Swing Low (which was responsible for creating the highest high), it marks a ChoCH event, signaling structural trend breakdown.

# Market Regime Detection Engine — Environment Analyzers

> In-depth calculations, scoring formulas, and mathematical metrics for the 6 environment processing modules.

---

## 1. Trend Environment (`TrendEnvironment`)

Evaluates the directional strength, stability, and lifecycles of market trends.

- **Trend Strength ($ADX$)**: Average Directional Index (ADX) over 14 periods.
- **Trend Stability ($TrendStability$)**: Coefficient of determination ($R^2$) of a linear regression line fitted to the close prices over a rolling 30-bar window.
  $$TrendStability = R^2 \in [0.0, 1.0]$$
- **Trend Acceleration**: Rate of change of the slope of the linear regression line over a rolling 5-period window.
- **Trend Exhaustion**: Triggers when the price distance to the 20-period EMA exceeds $3.0$ standard deviations (Bollinger Band $z$-score $\ge 3.0$) while the RSI is in extreme territory ($RSI \ge 80$ or $RSI \le 20$).

---

## 2. Volatility Environment (`VolatilityEnvironment`)

Measures price range fluctuations, classifying markets as compressed or expanding.

- **Realized Volatility ($RV$ )**: Rolling annualized standard deviation of daily log returns:
  $$RV = \sqrt{252 \times \sum_{i=1}^{N} \frac{(r_i - \bar{r})^2}{N-1}}$$
- **Relative Volatility ($R_{vol}$)**: Ratio of current ATR (14) to the 200-period average ATR:
  $$R_{vol} = \frac{ATR_{14}}{ATR_{200}}$$
- **Volatility Compression (Squeeze)**: Identifies market contraction when Bollinger Band Width falls below Keltner Channel Width:
  $$BB_{Width} < KC_{Width}$$
  *Signals high probability of dynamic breakout expansion.*

---

## 3. Liquidity Environment (`LiquidityEnvironment`)

Analyzes order book depth and transaction execution quality.

- **Spread Quality ($S_{quality}$)**: Rolling average of the bid-ask spread relative to the mid price:
  $$S_{quality} = \frac{Ask - Bid}{Mid\_Price} \times 10000 \quad (\text{in bps})$$
- **Volume Consistency**: Coefficient of variation ($CV$) of volume over a 20-period window:
  $$CV_{volume} = \frac{\sigma_{volume}}{\mu_{volume}}$$
  - *Low $CV$ ($< 0.5$) indicates stable institutional participation.*

---

## 4. Market Breadth (`BreadthEnvironment`)

Tracks market-wide momentum indicators.

- **Advance/Decline Line ($A/D_{line}$)**: Cumulative running sum of net advancing stocks:
  $$A/D_{line, t} = A/D_{line, t-1} + (\text{Advances}_t - \text{Declines}_t)$$
- **Index Participation**: Ratio of index component stocks trading above their respective 50-period EMAs:
  $$\text{Participation} = \frac{\text{Stocks } > EMA_{50}}{\text{Total Index Components}} \times 100$$
  - *Participation $> 70\%$ flags strong market leadership.*

---

## 5. Sector Rotation (`RotationEnvironment`)

Tracks sector strength relative to a benchmark index (e.g. NIFTY 50) using the Relative Rotation Graph (RRG) model, mapping sectors to one of 4 quadrants:
1. **Leading**: Strong relative strength and positive momentum (outperforming).
2. **Weakening**: Strong relative strength but losing momentum (decelerating).
3. **Lagging**: Weak relative strength and negative momentum (underperforming).
4. **Improving**: Weak relative strength but gaining momentum (accelerating).

---

## 6. Macro Context (`MacroEnvironment`)

Integrates fundamental indicators from the **News Intelligence Engine**:
- **Interest Rate Trajectory**: Classified as `TIGHTENING`, `ACCOMMODATIVE`, or `NEUTRAL` based on central bank statements.
- **Inflation Regime**: Classified as `EXPANDING` or `MODERATING` based on CPI and WPI announcements.
- **Systemic Risk Context**: Evaluates macro sentiment scores (Risk-On vs Risk-Off) derived from news analytics.

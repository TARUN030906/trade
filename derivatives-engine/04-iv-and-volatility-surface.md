# Options & Derivatives Intelligence Platform — Volatility Smile & Surface

> Implied Volatility (IV) Rank & Percentile algorithms, Volatility smile models, and Volatility surface interpolations.

---

## 1. Implied Volatility Metrics

The `ImpliedVolatilityEngine` calculates normalized IV relative metrics to identify underpriced or overpriced premiums:

- **Implied Volatility Rank ($IV_{rank}$)**: Represents current IV relative to its historical high-low range over a lookback window (typically 252 days):
  $$IV_{rank} = 100 \times \left( \frac{IV_{current} - IV_{min}}{IV_{max} - IV_{min}} \right)$$
- **Implied Volatility Percentile ($IV_{percentile}$)**: Percentage of days in the lookback window where historical IV was lower than the current IV:
  $$IV_{percentile} = 100 \times \left( \frac{\text{Count of Days } (IV_{historical} < IV_{current})}{\text{Total Days in Period}} \right)$$

---

## 2. Volatility Smile & Skew Analysis

- **IV Smile (Strike Skew)**: Plots IV across different strikes for a single expiry. In equity options, this curve typically slopes downward (creates a skew) as out-of-the-money puts trade at a volatility premium due to tail-risk hedging.
- **Volatility Term Structure (Expiry Skew)**: Plots IV for a specific strike across different expiry dates to show market expectations over time.

---

## 3. 3D Volatility Surface Interpolation

The `VolatilitySurfaceEngine` maps IV profiles across two dimensions (Strike Price and Time to Expiry):

```
       Implied Volatility (z)
                 ▲
                 │     / \     Volatility Surface Model
                 │    /   \
                 │   /     \
                 │  /_______\________________ Expiry Time (y)
                 │ /
                 └────────────────────────► Strike Price (x)
```

### Numerical Methods
Since not all strikes trade actively, the engine interpolates the surface using:
- **Cubic Splines / SABR Volatility Model**: Interpolates between grid points while maintaining arbitrage-free constraints.
- **SABR Parameters Calibration**:
  $$\sigma(K, F) = f(\alpha, \beta, \rho, \nu)$$
  Matches the implied volatility smile using forward rate ($F$), strike ($K$), and fitting parameters ($\alpha$ volatility level, $\beta$ elasticity, $\rho$ correlation, $\nu$ vol-of-vol).

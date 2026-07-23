# Options & Derivatives Intelligence Platform — Option Chain & Greeks

> Option chain processing pipelines and Greeks mathematical calculation models.

---

## 1. Option Chain Processing Loop

The `OptionChainService` builds a real-time option chain by processing incoming tick feeds for both Calls and Puts across strike prices and expiries:

- **Ingress Fields**:
  - `ltp` (Last Traded Price), `previous_close`
  - `bid`, `ask`, `bid_quantity`, `ask_quantity`
  - `volume`, `open_interest`, `change_in_oi`
  - `implied_volatility` (IV)

---

## 2. Greeks Engine Calculations

First-order and second-order Greeks help measure option price sensitivity relative to underlying assets, time, and volatility. The platform implements calculation adapters using the **Black-Scholes-Merton** model (and binomial trees for American-style options):

### 2.1 First-Order Greeks
- **Delta ($\Delta$)**: Sensitivity to underlying price changes:
  $$\Delta_{Call} = N(d_1), \quad \Delta_{Put} = N(d_1) - 1$$
- **Gamma ($\Gamma$)**: Sensitivity of Delta to underlying price shifts:
  $$\Gamma = \frac{n(d_1)}{S \sigma \sqrt{T}}$$
- **Theta ($\Theta$)**: Sensitivity to time decay:
  $$\Theta_{Call} = -\frac{S n(d_1) \sigma}{2 \sqrt{T}} - r K e^{-rT} N(d_2)$$
- **Vega ($\nu$)**: Sensitivity to volatility changes:
  $$\Vega = S \sqrt{T} n(d_1)$$
- **Rho ($\rho$)**: Sensitivity to interest rate movements:
  $$\rho_{Call} = K T e^{-rT} N(d_2)$$

### 2.2 Second-Order & Execution Greeks
- **Charm ($\frac{\partial \Delta}{\partial t}$)**: Delta decay over time.
- **Vanna ($\frac{\partial \Delta}{\partial \sigma}$)**: Sensitivity of Delta to volatility changes.
- **Vomma ($\frac{\partial \text{Vega}}{\partial \sigma}$)**: Sensitivity of Vega to volatility changes.
- **Speed ($\frac{\partial \Gamma}{\partial S}$)**: Sensitivity of Gamma to underlying price shifts.
- **Color ($\frac{\partial \Gamma}{\partial t}$)**: Gamma decay over time.

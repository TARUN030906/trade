# Historical Backtesting & Simulation Platform — Walk-Forward & Scenario Testing

> Walk-forward optimization boundaries, rolling/expanding training windows, and simulation crash scenarios.

---

## 1. Walk-Forward Testing Framework

To avoid overfitting strategies to specific historical regimes, the system supports automated **Walk-Forward Analysis (WFA)**:

```
  [ Window 1 ]  ███████████████▒▒▒▒▒▒
                 Train (In)     Val (Out)

  [ Window 2 ]         ███████████████▒▒▒▒▒▒
                        Train (In)     Val (Out)

  [ Window 3 ]              ███████████████▒▒▒▒▒▒
                             Train (In)     Val (Out)
```

- **In-of-Sample (Training Window)**: Period used to optimize strategy parameters (e.g. SMA lengths, indicator weights).
- **Out-of-Sample (Validation Window)**: Period used to test the optimized parameters on unseen data.
- **Rolling vs. Expanding Windows**:
  - **Rolling Window**: Stays fixed in size, sliding forward by a set interval (e.g., train on 12 months, validate on 3).
  - **Expanding Window**: The training start date remains fixed, and the window grows forward with each step (e.g., train on Year 1, validate on Month 13; then train on Year 1 + Month 13, validate on Month 14, etc.).

---

## 2. Simulation Scenario Management

Traders can evaluate strategy robustness by running simulations through curated historical scenarios:

- **Market Crashes**: Replays the 2008 Financial Crisis, 2020 COVID selloff, or flash crashes to test risk models under extreme systemic stress.
- **Price Gap Opens**: Simulates overnight events where prices reopen outside historical boundaries (e.g. NIFTY gap up/down by $+/-3\%$).
- **Volatility Regimes Shifts**: Tests strategies during quick transitions from low-volatility ranges to high-volatility trends.
- **Liquidity Contractions**: Widens bid-ask spreads and reduces order fill sizes to mimic dry market liquidity.
- **Flash Moves**: Simulates sharp intraday spikes and recoveries, testing stop loss execution slippage under low liquidity.

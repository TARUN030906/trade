# Risk Management & Risk Analytics Engine — Scenario Analysis & Stress Testing

> Market impact models, price gaps, volatility shocks, and correlations breakdowns.

---

## 1. Scenario Analysis Models

The `ScenarioAnalyzer` estimates potential portfolio losses ($\Delta E_{port}$) under specific hypothetical market events:

$$\Delta E_{port} = \sum_{p \in \text{OpenPositions}} \left( Q_p \times P_{current\_p} \times \Delta P_{scenario\_p} \times \text{DirectionMultiplier}_p \right)$$

### Predefined Scenarios Configuration

| Scenario Name | Shock Variable ($\Delta P_{scenario}$) | Volatility Adjuster | Description |
|---|---|---|---|
| **Price Gap Up** | $+5.0\%$ spot | $+15\%$ Volatility | Standard market opening gap up |
| **Price Gap Down** | $-5.0\%$ spot | $+20\%$ Volatility | Standard opening panic drop |
| **Volatility Spike** | $0.0\%$ spot | $+100\%$ Realized Vol | Sudden volatility spike (VIX explosion) |
| **Sector Shock** | $-15.0\%$ sector | $+35\%$ Sector Vol | Target sector crash (e.g. IT drop) |
| **Market Crash** | $-15.0\%$ market | $+150\%$ Volatility | Systemic liquidity event (Global selloff) |

---

## 2. Quantitative Stress Testing Simulations

Stress testing evaluates portfolio resilience during extreme market movements and structural breaks.

```
       [ Trigger: Stress Test Loop ]
                     │
                     ▼
       ┌──────────────────────────┐
       │ Ingest open positions &  │
       │ historical correlations  │
       └─────────────┬────────────┘
                     ▼
       ┌──────────────────────────┐
       │   Apply Stress Shocks:   │
       │- 99.9% value moves       │
       │- Correlation breakdown   │
       │- Spreads widen 500%      │
       └─────────────┬────────────┘
                     ▼
       ┌──────────────────────────┐
       │ Compute expected losses  │
       │ & liquidity constraints   │
       └─────────────┬────────────┘
                     ▼
       Persist stress report to PostgreSQL DB
```

### Stress Test Parameters
- **Correlation Breakdown**: Simulates a system-wide market crash where historically uncorrelated assets move in tandem:
  $$\rho_{i, j\_stressed} = 1.0 \quad \text{for all } i, j$$
- **Liquidity Contraction**: Increases bid-ask spreads by $500\%$ and reduces Average Daily Volume ($ADV_{30d}$) by $80\%$, calculating the estimated slippage cost if the portfolio had to liquidate immediately during a panic.
- **Simultaneous Loss Event**: Models the impact of all active stop-loss levels being breached concurrently with a $1.0\%$ gap price slip, estimating the maximum possible capital drawdown.

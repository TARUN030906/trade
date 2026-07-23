# Options & Derivatives Intelligence Platform — Max Pain & Option Flow

> Max Pain strike calculations models and unusual option flow analytics algorithms.

---

## 1. Max Pain Optimization Engine

The `MaxPainEngine` calculates the strike price at which option buyers would experience the maximum financial loss (or where option sellers would realize maximum profit) at expiry. The engine scans the option chain to minimize total option value at expiry:

### 1.1 Loss Equation
For each eligible strike price $K_{test}$, the total buyer loss ($L_{total}$) across all call and put contracts is calculated:

$$L_{total}(K_{test}) = \sum_{i} \left[ \text{OI}_{call}(K_i) \times \max(0, K_i - K_{test}) \right] + \sum_{j} \left[ \text{OI}_{put}(K_j) \times \max(0, K_{test} - K_j) \right]$$

Where:
- $\text{OI}_{call}(K_i)$ is Call Open Interest at strike $K_i$.
- $\text{OI}_{put}(K_j)$ is Put Open Interest at strike $K_j$.

```
       Buyer Loss ($)
             ▲
             │      \             /
             │       \           /    Loss Curve
             │        \         /
             │         \ _ _ _ /
             │            ▼ Lowest Point (Max Pain Strike)
             └─────────────────────────► Strike Price (K)
```

---

## 2. Option Flow Analytics Engine

The `OptionFlowEngine` parses the order stream to identify large institutional blocks and unusual trading activity:

- **Block Trades Filter**: Flags single transactions where the trade volume exceeds a configured threshold (e.g. $> 25,000$ contracts) or value (e.g. $> 5,000,000$ INR) on a single strike.
- **Sweeps Tracker**: Identifies large orders broken up and executed rapidly across multiple exchanges or expiries to fill a position.
- **Premium Expansion Alerts**: Monitors cases where option premiums double or triple within minutes, accompanied by a spike in volume.
- **OI Sudden Shifts**: Highlights intraday cases where Open Interest increases by $>50\%$ in under 10 minutes, indicating rapid positioning.

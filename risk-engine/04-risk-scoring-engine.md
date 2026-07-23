# Risk Management & Risk Analytics Engine — Risk Scoring Engine

> Scoring calculators, weighted aggregations, confidence intervals formulation, and explanation logic features.

---

## 1. Weighted Risk Aggregation Formulation

The `RiskScoringEngine` aggregates the normalized scores ($S_i$) from the aggregator using configured risk weights ($W_i \in [0.0, 1.0]$) to calculate a unified **Overall Risk Score ($RS_{overall}$)**:

$$RS_{overall} = \sum_{i=1}^{k} \left( W_i \times S_i \right)$$

$$\text{Subject to: } \sum_{i=1}^{k} W_i = 1.0$$

### Default Risk Weights Configuration

| Analyzer Category | Weight ($W_i$) | Default Threshold | Warning Trigger |
|---|---|---|---|
| **Portfolio Risk ($S_{port}$)** | `0.25` | $RS \ge 0.70$ | High Drawdown Alert |
| **Margin Risk ($S_{margin}$)** | `0.20$ | $RS \ge 0.85$ | Margin Call Simulation Alert |
| **Exposure Risk ($S_{exposure}$)** | `0.15` | $RS \ge 0.75$ | Concentration Drift Alert |
| **Position Risk ($S_{pos}$)** | `0.15` | $RS \ge 0.70$ | Size Level Alert |
| **Volatility Risk ($S_{vol}$)** | `0.15` | $RS \ge 0.80$ | Volatility Regime Shift Alert |
| **Liquidity Risk ($S_{liq}$)** | `0.10` | $RS \ge 0.75$ | High Slippage Risk Alert |

---

## 2. Confidence Level Estimation

The engine computes a **Confidence Score ($C_{score} \in [0.0, 1.0]$)** indicating data completeness and volatility state during calculation:

$$C_{score} = \text{CompletenessMultiplier} \times \left( 1.0 - \min\left(0.5, \frac{\sigma_{returns\_1h}}{\text{TargetVol}}\right) \right)$$

- **Completeness Multiplier**: Scaled from $0.0$ to $1.0$ based on online tick availability. If some historical volatility data is missing, the multiplier drops, reducing $C_{score}$ to warn downstream systems of lower confidence.

---

## 3. Explainability Engine Generation

To make risk scores actionable for traders and the AI Assistant, the scoring run generates structured natural-language explanations:

```json
{
  "portfolio_id": "port_demo_01",
  "overall_risk_score": 0.74,
  "risk_grade": "HIGH",
  "confidence": 0.92,
  "primary_drivers": [
    {
      "analyzer": "exposure_risk",
      "score": 0.82,
      "contribution": 0.123,
      "explanation": "High concentration detected in NIFTY options (HHI score = 0.28), exceeding the diversified threshhold limit."
    },
    {
      "analyzer": "margin_risk",
      "score": 0.725,
      "contribution": 0.145,
      "explanation": "Margin utilization has reached 72.5%, reducing the available cash buffer."
    }
  ],
  "mitigation_suggestions": [
     "Suggest reducing option sizes to bring the single-contract HHI concentration score below 0.22.",
     "Deposit additional virtual cash or close low-priority positions to increase the margin buffer to >30%."
  ]
}
```
---

## 4. Downstream Dispatches

Completed risk reports are saved to Redis DB 9 and broadcasted across risk channels to update dashboards and trigger warnings.

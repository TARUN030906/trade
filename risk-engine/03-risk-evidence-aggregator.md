# Risk Management & Risk Analytics Engine — Risk Evidence Aggregator

> Collation metrics, raw values normalization logic, and structured evidence matrices.

---

## 1. Evidence Normalization Pipeline

The `RiskEvidenceAggregator` gathers raw indicators from the layered analyzers and normalizes them into continuous decimal variables ($S_i \in [0.0, 1.0]$). This provides a consistent scale for evaluation.

```
       [ Raw Analyzer Signals Ingest ]
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
  [Margin: 82%] [Vol: RV=2.1] [Liq: LS=0.15]
        │             │             │
        ▼             ▼             ▼
 [ Normalise ]  [ Normalise ]  [ Normalise ]
  - S_margin=0.82 - S_vol=0.70  - S_liq=0.85
        │             │             │
        └─────────────┼─────────────┘
                      ▼
        [ Compiled Evidence Matrix ] (JSON payload)
```

### Normalization Logic Examples
1. **Margin Utilization Normalized Score ($S_{margin}$)**:
   $$S_{margin} = \min\left(1.0, \frac{\text{MarginUsed}}{\text{TotalMarginEquity}}\right)$$
2. **Relative Volatility Normalized Score ($S_{vol}$)**:
   $$S_{vol} = \frac{1}{1 + e^{-\left(RV - 1.5\right)}}$$
3. **Liquidity Normalized Score ($S_{liq}$)**:
   $$S_{liq} = 1.0 - LS_{score}$$

---

## 2. In-Memory Evidence Matrix Schema

The compiled evidence matrix is stored in memory as a JSONB structure:

```json
{
  "aggregator_id": "agg_908234-92834",
  "portfolio_id": "port_demo_01",
  "timestamp": "2026-07-18T10:45:00Z",
  "evidence_matrix": {
    "position_risk": {
      "raw_value": {"max_pos_size": 250000.0, "avg_rr": 1.8},
      "normalized_score": 0.45,
      "flag": "NORMAL"
    },
    "portfolio_risk": {
      "raw_value": {"drawdown_pct": 8.4, "var_95": 14200.0},
      "normalized_score": 0.65,
      "flag": "WARN"
    },
    "exposure_risk": {
      "raw_value": {"gross_exposure": 1250000.0, "concentration_hhi": 0.28},
      "normalized_score": 0.82,
      "flag": "CRITICAL"
    },
    "margin_risk": {
      "raw_value": {"margin_utilization_pct": 72.5},
      "normalized_score": 0.725,
      "flag": "WARN"
    },
    "volatility_risk": {
      "raw_value": {"relative_volatility": 1.25},
      "normalized_score": 0.42,
      "flag": "NORMAL"
    },
    "liquidity_risk": {
      "raw_value": {"min_liquidity_score": 0.85},
      "normalized_score": 0.15,
      "flag": "NORMAL"
    }
  }
}
```
---

## 3. Data Flow Integrations

The normalized outputs are forwarded directly to the **Risk Scoring Engine**, ensuring downstream decision components receive a standardized state representing consolidated portfolio vulnerabilities.

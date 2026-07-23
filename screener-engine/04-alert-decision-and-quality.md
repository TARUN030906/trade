# Market Screener & Intelligent Alert Platform — Alert Quality & Decision

> Alert Decision Engine, Alert Quality Score (AQS) calculations, and explainable payload models.

---

## 1. Alert Quality Score (AQS) Math Model

To prevent noise and low-quality alerts, the `AlertDecisionEngine` assigns an **Alert Quality Score (AQS)** of `[0.0, 1.0]` to every potential alert. AQS aggregates signals from multiple analyzers to evaluate trade signal strength:

$$AQS = w_c \cdot C_{base} + w_r \cdot R_{regime} + w_v \cdot V_{confirm} + w_p \cdot P_{confirm} + w_n \cdot N_{sentiment}$$

Where:
- $C_{base}$: Base indicator confidence (e.g. RSI crossing size).
- $R_{regime}$: Regime alignment score (e.g. $+1.0$ if trend-following match, $-0.5$ if range-bound trade in a trend).
- $V_{confirm}$: Volume verification factor (e.g. volume spike multiplier).
- $P_{confirm}$: Chart patterns confirmation factor.
- $N_{sentiment}$: News sentiment factor.
- $w_c, w_r, w_v, w_p, w_n$: Configured weights summing to $1.0$.

---

## 2. High-Quality Alert Schema

Every generated event payload includes structural evidence details matching TradeMind's AI explainability standards:

```json
{
  "alert_id": "alt_90234-92384",
  "symbol": "RELIANCE",
  "alert_type": "PRICE_BREAKOUT",
  "timeframe": "15m",
  "timestamp": "2026-07-18T16:00:00Z",
  "priority": "HIGH",
  "alert_quality_score": 0.88,
  "evidence": {
    "base_trigger": "Price crossed high band at 2450.0",
    "market_regime": "BULL_TREND",
    "volume_multiplier": 3.2,
    "pattern_details": {
      "pattern_type": "ASCENDING_TRIANGLE",
      "confidence": 0.85
    },
    "recent_related_news": [
      {"headline": "Reliance Q1 profits beat estimates", "sentiment": +0.8}
    ],
    "historical_occurrence": {
      "sample_size_days": 252,
      "occurrences_count": 8,
      "success_rate_subsequent_1h": 0.75
    }
  },
  "risk_notes": "Slippage risks elevated due to nearby options expiry walls at 2500 strike",
  "chart_url": "https://trademind.ai/charts/RELIANCE?t=15m&highlight=alt_90234"
}
```
---

## 3. Threshold Filters

Alerts are published only if their AQS exceeds configured minimum thresholds based on priority levels:
- **HIGH Priority Alerts**: minimum AQS $= 0.75$.
- **MEDIUM Priority Alerts**: minimum AQS $= 0.50$.
- **LOW Priority Alerts**: minimum AQS $= 0.35$.

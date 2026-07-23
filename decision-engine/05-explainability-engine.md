# AI Decision Support Engine — Explainability & Output

> Structured JSON payloads, natural text explanation builders, and risk disclosures.

---

## 1. Explainability Engine (`ExplainabilityEngine`)

The `ExplainabilityEngine` translates mathematical evaluations, confidence models, and resolved conflicts into clear, human-readable structured text, ensuring traders understand the rationale behind a signal.

```
 [ Scored Decision & Conflict Codes ]
                  │
                  ▼
      ┌───────────────────────┐
      │  ExplainabilityEngine │
      └───────────┬───────────┘
                  ├─► Compile Headline Summary
                  ├─► Compile Supporting/Conflicted Factors
                  ├─► Formatting risk alerts
                  │
                  ▼
   [ Final Output Intelligence Payload ]
```

- **Reasoning Assembly**:
  - The engine uses parameterized strings rather than black-box models to build reasons, ensuring consistent explainability.
  - *Example Template (Bullish Continuation)*:
    `"Strong bullish continuation on timeframe {timeframe} backed by {supporting_factors_count} factors including {strongest_factor}."`

---

## 2. Risk Disclosures & Alerts

If the `ConflictResolver` flags an active risk condition, the explainability block prepends a high-visibility warning:

- **Volatility Warning**: Spawns if ATR metrics indicate price expansion $\ge 2.0$x above normal limits, raising the risk of rapid price swings.
- **Liquidity Warning**: Triggers if bid-ask spreads expand beyond $0.15\%$.
- **Gap Risk Warning**: Triggers if prices lie near daily market open boundaries or pre-market close limits.

---

## 3. Decision Intelligence Schema

The final output is serialized as a JSON document and broadcast to the Redis event bus.

### JSON Payload Contract
```json
{
  "timestamp": "2026-07-18T16:26:00.123Z",
  "instrument": "NIFTY",
  "timeframe": "15m",
  "decision": {
    "dominant_trend": "BULLISH",
    "market_structure": "BULLISH_BOS",
    "confluence_state": "MODERATE_CONFLUENCE",
    "confidence_score": 72.8,
    "agreement_score": 85.0,
    "conflict_score": 15.0
  },
  "conflicts": [
    {
      "code": "EXHAUST",
      "severity": "MEDIUM",
      "description": "Bullish trend is intact but short-term RSI momentum is exhibiting bearish divergence."
    }
  ],
  "levels": {
    "entry_zone": [19830.00, 19850.00],
    "target_zone": [19920.00, 19950.00],
    "stop_loss": 19780.00,
    "nearest_support": 19810.00,
    "nearest_resistance": 19910.00
  },
  "explanation": {
    "summary": "NIFTY exhibits a moderate bullish setup on 15m timeframe as price breaks past key resistance targets, supported by increasing relative volume.",
    "supporting_factors": [
      "Bullish Break of Structure (BoS) confirmed on high volume",
      "Price maintains trade above 200 EMA support"
    ],
    "conflicting_factors": [
      "Bearish RSI divergence signals temporary upward exhaustion",
      "Overhead resistance at 19,910 limits immediate target space"
    ],
    "key_risk": "High volatility consolidation; watch for fakeouts if volume decays near 19,910."
  }
}
```

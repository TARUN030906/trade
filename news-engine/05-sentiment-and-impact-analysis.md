# Financial News Intelligence Engine — Sentiment & Impact

> Semantic sentiment classifiers, volatility impact scoring models, and structured news evidence mapping.

---

## 1. Quantitative Sentiment Analysis

The `SentimentAnalyzer` service evaluates semantic sentiment vector values for canonical events. To maintain precision, it handles specialized financial vocabulary (e.g. *"growth slowing"* can be bearish, while *"rate cut"* is often bullish for equities).

- **Sentiment Classifications**:
  - `POSITIVE`, `NEGATIVE`, `NEUTRAL`, `MIXED`
- **Sentiment Strength calculation**: Evaluates the intensity of positive or negative indicators.
- **Confidence Estimate**: Computes probability metrics identifying model accuracy:
  $$\text{Confidence} = \text{Softmax}(\text{Logits})_{winner} \times 100$$
  - *Where logits are derived from the classification model (e.g., FinBERT logits).*

---

## 2. Market Impact Analysis Model

The `ImpactAnalyzer` estimates the potential impact of a news event on the market.

```
 [ Event Category ] ──► Base Impact Value
                            │
                            ▼
                    [ Multipliers ]
                    ├─► Importance Level (w = 1.0 - 5.0)
                    ├─► Urgency Level (Immediate vs Delayed)
                    ├─► Sentiment Strength (0.0 to 1.0)
                            │
                            ▼
                     Market Impact Score
```

### 2.1 Impact Score Formula
The engine calculates a numerical **Market Impact Score** ($I_{score}$) from $0.0$ to $100.0$:

$$I_{score} = \text{min}\left( 100.0, \text{BasePriority}_{category} \times \text{Importance} \times (1.0 + \text{SentimentStrength}) \times \text{UrgencyMultiplier} \right)$$

- **Base Priority ($\text{BasePriority}$)**: Categorizes historical relevance (e.g., `POL` = 15.0, `EARN` = 8.0, `GEO` = 12.0).
- **Importance rating**: System scale from `1` (low priority) to `5` (macro economic changes).
- **Impact Duration Estimate**:
  - **IMMEDIATE_FLASH**: Affects price action for 1 to 15 minutes (e.g. Flash PMI release).
  - **INTRADAY**: Impacts the current trading session (e.g. Corporate earnings report).
  - **MACRO_PERSISTENT**: Impacts trends for weeks (e.g. Central bank interest rate hike).

---

## 3. Structured News Evidence Output Schema

The finalized news intelligence payload is structured to integrate with the Decision Support Engine:

```json
{
  "timestamp": "2026-07-18T10:31:00Z",
  "event_id": "evt_rbi_policy_2026_07_18",
  "headline": "RBI keeps repo rate flat at 6.5%",
  "category": "INFLATION_POLICY",
  "sentiment": {
    "polarity": "NEGATIVE",
    "strength": 0.72,
    "confidence": 92.5
  },
  "impact": {
    "score": 85.0,
    "urgency": "IMMEDIATE_FLASH",
    "estimated_duration": "MACRO_PERSISTENT",
    "affected_instruments": ["NIFTY", "BANKNIFTY", "RELIANCE", "HDFCBANK"],
    "affected_sectors": ["BANKING", "REAL_ESTATE"]
  },
  "explanation": {
    "summary": "RBI leaves repo rates unchanged pointing to persistent inflation fears; hawkish stance negative for rate-sensitive banking sectors.",
    "risk_notes": "Immediate downside pressure on housing finance and banking instruments; short-term volatility spikes expected."
  }
}
```

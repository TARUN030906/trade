# AI Research Assistant — Retrieval & Evidence Aggregation

> Retrieval adapters, data integration routines, and Evidence Aggregator context formatting schemas.

---

## 1. Context Retrieval Pipeline

The `ResearchRetrievalEngine` translates user prompts into structured queries for the platform's core engines, acting as a bridge to real-time data:

```
                          [ User Question: "Why did NIFTY drop?" ]
                                             │
                                             ▼
                             [ Detect Intent & Entities ]
                                    (NIFTY, recent)
                                             │
                        ┌────────────────────┼────────────────────┐
                        ▼                    ▼                    ▼
             [ Query News Engine ]   [ Query Chart Engine ]   [ Query Risk Engine ]
             (Fetch related news)    (Fetch recent ticks)     (Fetch drawdown)
                        │                    │                    │
                        └────────────────────┬────────────────────┘
                                             ▼
                                [ Evidence Aggregator ]
                                (Build context payloads)
```

---

## 2. Platform Service Adapters

Retrieval queries are structured and dispatched to specific dashboard API adapters:

- **Technical Adapter**: Ingests average prices, candle summaries, support/resistance levels, and indicator values.
- **Pattern Adapter**: Fetches recent candlestick patterns, breakout confirmations, and pattern success rates.
- **Risk Adapter**: Gathers portfolio VaR, current drawdowns, and position concentration metrics.
- **News Adapter**: Retrieves recent news headlines, sentiment scores, and relevance weights.
- **Derivatives Adapter**: Ingests PCR profiles, options flow anomalies, open interest buildups, and Max Pain points.

---

## 3. Evidence Aggregator Context Formatting

The output from the retrieval adapters is consolidated into a structured JSON payload. This payload provides a clear, factual context window for the LLM reasoning layer:

```json
{
  "retrieval_timestamp": "2026-07-18T16:00:00Z",
  "symbol": "NIFTY",
  "timeframe": "15m",
  "evidence_sources": {
    "technical_summary": "RSI at 28.5 (Oversold), spot price below 50 EMA (Bearish)",
    "pattern_events": [
      {"pattern": "BEARISH_ENGULFING", "confidence": 0.85, "timestamp": "2026-07-18T15:45:00Z"}
    ],
    "risk_state": {
      "overall_risk_score": 0.72,
      "max_drawdown": 1.85,
      "primary_driver": "High volatility alignment"
    },
    "recent_news": [
      {"headline": "US Inflation rates rise beyond expected estimates", "sentiment": -0.65}
    ],
    "derivatives": {
      "pcr": 0.78,
      "oi_buildup": "Short Build-up on near At-the-Money strikes"
    }
  }
}
```
---

## 4. Grounding and Fact Verification

To prevent hallucinations, the reasoning engine compares LLM draft responses against the compiled evidence table. Any assertion not grounded in the retrieved dataset is flagged and removed before delivery to the user.

# AI Technical Analysis Engine — Confluence & Evidence Aggregator

> Multi-timeframe confluence scoring models, evidence mapping rules, and unified technical intelligence schemas.

---

## 1. Evidence Aggregator (`EvidenceAggregator`)

The `EvidenceAggregator` gathers analysis data frames from the 6 micro-analyzers for every active instrument. It matches outcomes across timeframes and applies a mathematical weights matrix to calculate the final **Confluence Score**.

```
    Trend: Bullish (w = 0.25) ───┐
 Momentum: Buying (w = 0.20) ────├─► [ Evidence Aggregator ] ─► Confluence Score: 85%
Structure: Bullish (w = 0.35) ───┤
 S/R Zones: Support (w = 0.20) ──┘
```

### 1.1 Mathematical Confluence Scoring Matrix
The engine combines qualitative analyzer flags into a quantitative score $S_{confluence}$ (from -100 for extreme bearish confluence, to +100 for extreme bullish confluence):

$$S_{confluence} = \sum (DirectionValue_{analyzer} \times Strength_{analyzer} \times Weight_{analyzer})$$

| Analyzer Subsystem | Directional Value ($DirectionValue$) | Strength Multiplier ($Strength$) | Assigned Weight ($Weight$) |
|---|---|---|---|
| **Trend** | Bearish (`-1`), Sideways (`0`), Bullish (`1`) | ADX / 100 (0.0 to 1.0) | `0.25` |
| **Momentum** | Selling (`-1`), Neutral (`0`), Buying (`1`) | Momentum Score / 100 (0.0 to 1.0) | `0.20` |
| **Market Structure** | Bearish-ChoCH (`-1`), Daily LH (`-0.5`), Bullish-BoS (`1`) | Structural significance (0.5 to 1.0) | `0.30` |
| **Supply / Demand** | Supply/Resistance Area (`-1`), Demand/Support Area (`1`) | Zone strength rating (1 to 5) / 5 | `0.15` |
| **Volume Confirmation** | No Confirmation (`0`), Confirmed Trend (`1`) | Relative Volume ($RVol$) ratio / 3.0 | `0.10` |

*If the absolute Confluence Score exceeds $70.0$, the Aggregator generates a high-confidence signal.*

---

## 2. Multi-Timeframe Confluence Alignment

Traders make decisions based on multiple timeframes. The engine evaluates:
- **Macro Trend Alignment**: If the Daily trend state matches the 1-Hour and 15-Minute trend states, the **Confidence Estimate** is multiplied by $1.2$ (Confluence Boost).
- **Timeframe Conflict Penalty**: If the 15-Minute trend is Bullish but the 4-Hour trend is Bearish, a structural warning is appended to the `conflicting_factors` list, reducing overall confidence.

---

## 3. Structured Output Schema (JSON Contract)

The final intelligence output is published to Redis Pub/Sub channel `intelligence:{instrument}` in JSON format:

```json
{
  "timestamp": "2026-07-18T16:04:17.123Z",
  "instrument": "NIFTY",
  "timeframe": "15m",
  "trend": {
    "state": "BULLISH",
    "strength": "STRONG",
    "confidence_pct": 82.5
  },
  "momentum": {
    "pressure": "BUYING",
    "score": 75.0,
    "divergence_spotted": "REGULAR_BULLISH"
  },
  "volatility": {
    "state": "EXPANSION",
    "atr": 42.15,
    "score": 68.0
  },
  "market_structure": {
    "swing_high": 19890.30,
    "swing_low": 19830.00,
    "last_break_type": "BOS_BULLISH"
  },
  "zones": {
    "nearest_support": 19810.00,
    "nearest_resistance": 19910.00,
    "demand_order_block": [19780.00, 19810.00]
  },
  "confluence": {
    "score": 78.5,
    "confidence_multiplier": 0.85,
    "evidence_summary": "Strong bullish trend continuation backed by high relative buying volume and demand order block support.",
    "supporting_factors": [
      "Bullish Break of Structure (BoS) on 15m",
      "Relative Volume (RVol) = 2.89",
      "RSI momentum breakout above 60"
    ],
    "conflicting_factors": [
      "Immediate overhead resistance at 19,910",
      "4H macro trend is rangebound"
    ]
  }
}
```

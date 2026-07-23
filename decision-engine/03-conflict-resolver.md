# AI Decision Support Engine — Conflict Resolution

> Structural pricing contradiction matrices, logic sorting tables, and resolution explainers.

---

## 1. Conflict Evaluation Logic

The `ConflictResolver` checks the aggregated evidence array for opposing technical indicator layouts. Instead of silently averaging out conflicting metrics, the system categorizes structural conflicts and labels them transparently.

```
                  ┌──────────────────────────────┐
                  │      ConflictResolver        │
                  └──────────────┬───────────────┘
                                 │ Evaluates Matrix
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│Trend vs Divergence│    │Momentum vs Vol   │    │Breakout vs Res   │
│ - Price rising    │    │ - Momentum rising│    │ - Level broken   │
│ - RSI falling     │    │ - Volume falling │    │ - Res overhead   │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

---

## 2. Technical Conflict Resolution Matrices

The resolver matches active evidence against four primary structural conflicts:

### 2.1 Conflict 1: Bullish Trend + Bearish Divergence
- **Scenario**: Price is in a macro uptrend (Price > EMA 200), but RSI or MACD registers lower highs (Bearish Divergence).
- **Resolution Strategy**: The engine classifies this as **EXHAUSTING_BULLISH**. It holds the bullish trend context but scales down the trend's weight parameter by $50\%$ and appends a warning: *“Trend is intact but momentum is slowing; exhaustion patterns are likely.”*

### 2.2 Conflict 2: Strong Momentum + Weak Volume
- **Scenario**: Price breaks out or rallies with high momentum, but Relative Volume ($RVol$) is low ($< 1.0$).
- **Resolution Strategy**: Classifies as **UNSUPPORTED_MOMENTUM**. It flags high risk of a bull trap and reduces the overall confidence score, warning that institutional volume is missing.

### 2.3 Conflict 3: Bullish Breakout + Immediate Resistance Overhead
- **Scenario**: Chart pattern indicates a bullish breakout, but a major historical supply zone lies within $0.5\%$ of the current price.
- **Resolution Strategy**: Classifies as **COMPRESSED_BREAKOUT**. The engine caps the upside expectation and adds a risk flag: *“Upside target is limited by near-term institutional resistance.”*

### 2.4 Conflict 4: Positive News Sentiment + Bearish Structure
- **Scenario**: NLP news pipeline registers bullish scores, but local market structure shows consecutive lower lows.
- **Resolution Strategy**: Classifies as **SENTIMENT_STRUCTURE_CONFLICT**. Technical structural levels supersede news sentiment. The engine treats the news breakout attempt as high-risk until structural elements confirm a Change of Character (ChoCH).

---

## 3. Conflict Matrix Resolution Database

The Conflict Resolver formats outputs matching this JSON schema:

| Conflict Code | Severity | Affected Weight | Resolution Output Detail |
|---|---|---|---|
| `EXHAUST` | Medium | Trend weight $\times$ 0.5 | Trend continues but exhibits fatigue. |
| `NO_VOL` | High | Momentum weight $\times$ 0.3 | Momentum move operates without institutional backing. |
| `BLOCKED` | High | Target target $\times$ 0.4 | Immediate overhead resistance limits upside paths. |
| `S_CON` | Medium | News weight $\times$ 0.2 | Sentiment changes, but market structure still trends down. |

This matrix ensures that conflicting evidence decreases signal confidence, preventing bad trades in messy markets.

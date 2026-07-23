# Market Screener & Intelligent Alert Platform — Condition Evaluator

> Condition evaluation pipeline schema layouts, logical operators evaluators, and input filter parameters mappings.

---

## 1. Dynamic Condition Evaluator Pipeline

The `ConditionEvaluator` acts as the processing engine of the scanner workspace. It validates technical and regime inputs before triggering alert decisions:

```
        [ Ingest Real-Time Technical Feed ]
                       │
                       ▼ 
         [ Parse Rule Logic Variables ] (User Watchlists)
                       │
       ┌───────────────┴───────────────┐
       ▼ (Passes Thresholds?)          ▼ (Fails Bounds?)
 [ Ingress Condition Approved ]   [ Block Signal Processing ]
  - RSI Overbought (>70)           - RSI within trend limits
  - Vol SMA Cross                  - News sentiment negative
       │
       ▼
 [ Forward to Alert Decision Engine ]
```

---

## 2. Supported Condition Inputs

Evaluations can combine multiple inputs using flexible logic groups:

- **Technical Indicators**: MACD crossovers, RSI reaches, EMA lines tests.
- **Pattern Match Targets**: Ingests flags from the Pattern Detector (e.g., Doji formations, double tops).
- **Market Structure**: Breaks of Structure (BoS) or sweeps.
- **Derivatives Vectors**: OI build-ups, Option PCR ratios, Implied Volatility shifts.
- **Market Regime**: Ingests active regime classifications (e.g. Bullish high volatility).
- **News Sentiment**: Sentiment scores for target symbols.
- **Portfolio States**: Free cash margin limits or drawdown limits.
- **Trading Session Times**: Intraday sessions, pre-market phases.

---

## 3. Logical Operators Parsing

The engine supports logical operations to evaluate composite rules:
- **AND / OR / NOT**: Combines conditions (e.g. `(RSI > 70 AND Vol Spike) OR Pattern Detected`).
- **Nesting Rules**: Grouping conditions inside priority brackets.
- **Priority Evaluator**: Orders execution paths by evaluating cheap indicators (e.g. price and volume) before calling heavier calculations (e.g. pattern matching or ML models).

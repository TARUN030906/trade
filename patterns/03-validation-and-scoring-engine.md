# Pattern Recognition Engine — Validation & Scoring

> Quality metrics verification, structural context filters, and dynamic pattern reliability scoring equations.

---

## 1. Validation Engine (`ValidationEngine`)

Before classification is broadcast, every candidate pattern detected by the scanning daemons must be validated against context rules and verified for false targets.

```
       Candidate Pattern (e.g. Hammer)
                     │
                     ▼
             ┌───────────────┐
             │ValidationRules│
             └───────┬───────┘
                     ├─► Check Volume Confirm: Vol > SMA(Vol,20)
                     ├─► Check Trend Context: In downtrend?
                     ├─► Structure Align: Hits demand zone?
                     │
            ┌────────┴────────┐
            ▼                 ▼
        [ Valid ]        [ Invalid ]
      Proceed to Scorer    Discard & Log Warning
```

### Validation Parameters
Every validated pattern outputs an envelope conforming to this payload schema:

- **Supporting Evidence**: An array of positive technical confluences.
  - *Example: `["Relative Volume (RVol) = 2.4", "Stochastic RSI oversold (< 20)"]`*
- **Conflicting Evidence**: Technical details that run counter to the pattern's direction.
  - *Example: `["Immediate overhead monthly resistance at 19,890"]`*
- **Trend Context**: Mapped context identifying if the pattern is counter-trend or trend-following.
- **Market Structure Context**: Evaluates if the pattern lies near structural zones (e.g. Order Blocks, Fair Value Gaps). Returns `CONFLUENT` if the pattern overlaps with a key level.
- **Risk Notes**: Flags potential warnings (e.g. *"Volatility is compressing; breakout false alarms are high."*).

---

## 2. Pattern Scoring Engine (`PatternScorer`)

Calculates a final **Pattern Quality Score** (from `0` to `100`) indicating how closely the candidate matches the ideal pattern shape.

### 2.1 Quality Score Calculation Formula
The scoring engine combines structural and contextual metrics:

$$\text{Quality Score} = \text{Norm}\left( w_{sym} \cdot S_{symmetry} + w_{vol} \cdot S_{volume\_pct} + w_{context} \cdot S_{context\_support} + w_{timeframe} \cdot S_{mtf} \right)$$

- **Symmetry Score ($S_{symmetry}$)**: Measures shape deformity. For a double bottom, it evaluates the height delta between the two valleys:
  $$S_{symmetry} = \max\left(0, 1 - \frac{|Bottom_1 - Bottom_2|}{\max(Bottom_1, Bottom_2)} \times 10\right) \times 100$$
- **Volume Score ($S_{volume\_pct}$)**: Scores volume profiles compared to ideal trends (e.g., volume decreasing during the middle consolidation of a flag, then spiking on breakout):
  - *Ideal volume matches score 100, standard volume 50, flat volume 0.*
- **Context support ($S_{context\_support}$)**: Scores alignment with major S/R or demand zones (Score 100 if overlapping, 0 if in the middle of a range).
- **Multi-timeframe Agreement ($S_{mtf}$)**: Ranks validation alignment across adjacent higher timeframes (e.g. 5m breakout aligned with 1H bullish structure = 100).
- **Weights Matrix**:
  - $w_{sym} = 0.35$ (Shape details)
  - $w_{vol} = 0.25$ (Volume verification)
  - $w_{context} = 0.25$ (Support/Resistance overlaps)
  - $w_{timeframe} = 0.15$ (MTF alignment)

---

## 3. Reliability & Outcome Statistics Interface

The `PatternScorer` links directly to the **Historical Stats Engine** to calculate the **Reliability Estimate**:

$$\text{Reliability Estimate} = \text{Historical Success Rate} \times \left( \frac{\text{Historical Occurrences}}{10 + \text{Historical Occurrences}} \right)$$

- **Dampening Factor**: This calculation scales down the reliability rating for rare patterns (low occurrence count), preventing small sample size anomalies from distorting accuracy indicators.
- **Output Action**: The computed scoring array is packaged into the pattern data, allowing traders to sort watchlists by quality metrics.

# AI Decision Support Engine — Confidence Model

> Quantitative confidence scoring, clarity indicators, stability metrics, and data completeness checks.

---

## 1. Confidence Framework Overview

Rather than generating arbitrary confidence percentages, the **Confidence Engine** computes a multi-dimensional metric based on the quality and consistency of the underlying data.

```
  Evidence Quality (30%) ───────┐
   Market Clarity (30%) ────────┼─► [ Confidence Engine ] ──► Overall Confidence Score
  Signal Stability (25%) ───────┤
 Data Completeness (15%) ───────┘
```

---

## 2. Confidence Metric Formulations

The overall Confidence percentage ($C_{total}$) is calculated out of 100:

$$C_{total} = \text{Norm}\left( 0.30 \cdot Q_{evidence} + 0.30 \cdot M_{clarity} + 0.25 \cdot S_{stability} + 0.15 \cdot D_{completeness} \right)$$

### 2.1 Evidence Quality Score ($Q_{evidence}$)
Measures the reliability of the supporting indicators based on their historical accuracy database ratings:

$$Q_{evidence} = \frac{\sum (Confidence_{evidence} \times Reliability_{evidence})}{\sum Weight_{evidence}}$$

- *Where $Reliability_{evidence}$ is the historical success rate retrieved from the pattern analytics database.*

### 2.2 Market Clarity Score ($M_{clarity}$)
Decreases when there are conflicting signals in the market, expressing market noise:

$$M_{clarity} = \max\left(0, 100 - \sum \text{SeverityWeight}_{conflict}\right)$$

- *Where each active conflict (e.g. `NO_VOL` or `EXHAUST`) penalizes clarity.*

### 2.3 Signal Stability Score ($S_{stability}$)
Evaluates consistency over time. If a signal changes between bullish and bearish within a few bars, stability declines:

$$S_{stability} = 100 \times \left(1 - \frac{\text{Directional Flips in last 10 bars}}{10}\right)$$

### 2.4 Data Completeness Score ($D_{completeness}$)
Measures availability of crucial data feeds. If options volume or volatility feeds are missing, completeness drops, capping overall confidence:

$$D_{completeness} = \left(\frac{\text{Active Feed Count}}{\text{Total Configured Feeds}}\right) \times 100$$

---

## 3. Confidence Level Thresholds

Completed confidence calculations categorize the overall output status:

- **High-Confidence Confluence ($C_{total} \ge 75.0$)**: All parameters align, indicating strong signal consistency.
- **Moderate Confluence ($50.0 \le C_{total} < 75.0$)**: Core indicators align, but some minor conflicts or low-volume conditions exist.
- **Low-Confidence / Range ($C_{total} < 50.0$)**: High conflict rates or lack of historical reliability. Decision support locks these setups to prevent false trading alerts.

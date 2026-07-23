# Options & Derivatives Intelligence Platform — Open Interest & PCR Analytics

> Open Interest build-ups tracking, Put-Call Ratio formulations, and strike walls analysis models.

---

## 1. Open Interest Build-Up Classifications

The `OpenInterestEngine` monitors real-time changes in price ($Price_{change}$) and Open Interest ($OI_{change}$) to classify market sentiment:

| Price Change | OI Change | Build-up Classification | Market Sentiment |
|---|---|---|---|
| Positive ($>0$) | Positive ($>0$) | **Long Build-up** | Strong Bullish Bias |
| Negative ($<0$) | Negative ($<0$) | **Long Unwinding** | Bullish Liquidation |
| Negative ($<0$) | Positive ($>0$) | **Short Build-up** | Strong Bearish Bias |
| Positive ($>0$) | Negative ($<0$) | **Short Covering** | Bearish Liquidation / Short Squeeze |

---

## 2. Put-Call Ratio (PCR) Formulations

The `PCREngine` calculates volume and open interest ratios across expiries and strike price bands:

- **Overall PCR (OI-based)**:
  $$PCR_{OI} = \frac{\sum \text{Open Interest of Puts}}{\sum \text{Open Interest of Calls}}$$
- **Volume PCR**: Measures active trading flow:
  $$PCR_{Volume} = \frac{\sum \text{Volume of Puts}}{\sum \text{Volume of Calls}}$$
- **Strike-wise PCR**: Pinpoints support and resistance concentrations:
  $$PCR_{Strike}(K) = \frac{\text{OI of Puts}(K)}{\text{OI of Calls}(K)}$$

---

## 3. High OI Strike Walls & Liquidity Areas

The `StrikeAnalysisEngine` scans the option chain to identify support, resistance, and liquidity zones:

- **OI Walls (Major Support & Resistance)**:
  - **Upper Wall (Resistance)**: Call strike price $K$ with the highest accumulated Call Open Interest.
  - **Lower Wall (Support)**: Put strike price $K$ with the highest accumulated Put Open Interest.
- **OI Momentum Indicator**:
  $$OI_{momentum} = \frac{d(\text{OI})}{dt}$$
  Detects points where institutional traders are adding or removing positions rapidly.

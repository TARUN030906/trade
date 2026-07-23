# Chart Workspace — Event-Driven Decision Engine

> The core event-driven topology of the market analysis pipeline, establishing a robust Evidence Aggregator and Decision Engine logic path.

---

## 1. Pipeline Topology

Subsystems communicate exclusively through the **Market Event Bus**, publishing signals and analysis markers to an **Evidence Aggregator**. A central **Decision Engine** evaluates these aggregated indicators against risk thresholds before triggering the **Paper Trading Engine**.

```
                   ┌───────────────────────────────┐
                   │       Live Market Data        │
                   └───────────────┬───────────────┘
                                   │ Raw Tick / OHLC
                                   ▼
                   ┌───────────────────────────────┐
                   │       Market Event Bus        │
                   └───────────────┬───────────────┘
                                   │
      ┌────────────────┬───────────┼───────────┬────────────────┐
      ▼                ▼           ▼           ▼                ▼
┌──────────┐    ┌──────────┐  ┌─────────┐ ┌──────────┐    ┌──────────┐
│Charts    │    │Indicators│  │AI Engine│ │Patterns  │    │News      │
│Renderer  │    │Calculator│  │Forecast │ │Detector  │    │Sentiment │
└─────┬────┘    └────┬─────┘  └───┬─────┘ └────┬─────┘    └────┬─────┘
      │              │            │            │               │
      │   Analysis States (e.g. Trend, Overbought, Buy)        │
      └────────────────┼───────────┼───────────┼────────────────┘
                       │
                       ▼
        ┌───────────────────────────────┐
        │      Evidence Aggregator      │
        │   (Indicator & Vector Sync)   │
        └──────────────┬────────────────┘
                       │ Actionable Multi-Factor Signal Struct
                       ▼
        ┌───────────────────────────────┐
        │        Decision Engine        │
        │  (Risk Profile & Validation)  │
        └──────────────┬────────────────┘
                       │ Approved Trade Intent Block
                       ▼
        ┌───────────────────────────────┐
        │     Paper Trading Engine      │
        │   (Execution & Order Fill)    │
        └───────────────────────────────┘
```

---

## 2. Evidence Aggregator (`EvidenceAggregator`)

The `EvidenceAggregator` subscribes to analysis channels from the subsystems and groups incoming signals by instrument token. It computes a unified **Confluence Score** dynamically.

### Aggregator Logic Schema
- **Input Channels**:
  - `subsys:indicator:{symbol}` — MACD, RSI, VWAP crossovers
  - `subsys:ai:{symbol}` — Forecast vectors, trend strengths
  - `subsys:pattern:{symbol}` — Chart patterns (Double Bottom, flags)
  - `subsys:news:{symbol}` — NLP Sentiment scores (-1 to +1)
- **Aggregation Logic**:
  - Groups incoming signals by instrument token.
  - Computes a unified **Confluence Score** using a weighted model:
    $$S_{confluence} = w_{ai} \cdot C_{ai} + w_{indicator} \cdot I_{score} + w_{pattern} \cdot P_{score} + w_{news} \cdot N_{sentiment}$$
  - **Dynamic Thresholding**: Normalizes the final score to a scale of `0.0` to `1.0`. Scores above `0.75` trigger an actionable state update.

---

## 3. Decision Engine (`DecisionEngine`)

The `DecisionEngine` acts as an automated risk gateway. It validates actionable alerts against structural constraints before routing trades to execution:

```
Actionable Signal (Confluence > 0.75) 
  │
  ▼
[ Risk Verification Block ]
  ├─► User Daily Loss Check: Daily Loss < Max Allowed?
  ├─► Margin Verification: Portfolio Balance >= Required Margin?
  ├─► Drawdown Check: Max Drawdown threshold breached?
  ├─► Position Correlation Check: Similar trades currently active?
  │
  ├──► Fails any: Drop Signal & Log Refusal Reason
  └──► Passes all: Create Trade Intent Object (Limit/Market order parameters)
```

- **Output Actions**:
  - Generates a **Trade Intent Object** containing order parameters (stop loss, profit target, and trailing offset) and passes it to the Paper Trading Engine.
  - Publishes execution states directly back to the visual charting dashboard to draw active orders.

---

## 4. Paper Trading Engine (`PaperTradingEngine`)

Executes paper orders within a local simulated ledger.

- **Execution Flow**:
  1. **Order Reception**: Receives the Trade Intent Object.
  2. **Margin Allocation**: Deducts required initial margin from virtual cash accounts.
  3. **Order Matching Loop**: Matches orders against incoming ticks from the WebSocket feed.
     - *Simulates execution slippage based on bid/ask spreads.*
  4. **Position Tracking**: Updates current portfolio PnL and active trailing stop zones.
  5. **Order Settlement**: Renders final trade analytics to the database.

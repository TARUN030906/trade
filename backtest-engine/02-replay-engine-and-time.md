# Historical Backtesting & Simulation Platform — Replay Engine & Time Controller

> Replay modes, chronological step loops, time constraint validation rules, and multi-source data ingestion inputs.

---

## 1. Replay Engine Modes

The `ReplayEngine` controls how historical intervals are stepped and dispatched to downstream consumer adapters:

- **Tick-by-Tick Replay**: Processes raw exchange trades and bid-ask spreads sequentially, reproducing high-frequency executions.
- **Bar Replay**: Streams interval summaries (1m, 1h, Daily OHLC candles), triggering analysis at the close of each bar.
- **Accelerated Replay**: Skips inactive periods (nights, holidays, sideways ranges without orders) to speed up long-term simulations.
- **Step-by-Step Replay**: Pauses execution after each event, allowing traders or the AI evaluation platform to inspect variables manually before proceeding.

---

## 2. Chronological Time Controller

To guarantee zero look-ahead bias (where a strategy inadvertently uses future information to make trading decisions), the `TimeController` maintains strict chronological controls.

```
       [ Tick Data Loader: Timestamp T_target ]
                          │
                          ▼
            [ TimeController Clock Target ]
                          │
       ┌──────────────────┴──────────────────┐
       ▼ (Check Event Source Timestamp T_event)
  [ T_event <= T_target? ] ──► [ Publish Event to Bus ]
  - News events                - Advances simulation clock
  - Macro announcements        
  - Tick updates
       │
       ▼ (T_event > T_target?)
  [ Block Event Publish ] ──► (Pause loader read until clock advances)
```

- **Future Leak Prevention**: The simulation clock acts as a validator. Data loader components cannot query index items beyond the current simulation clock value.

---

## 3. Historical Data Loader Ingest Parameters

The data loader fetches historical market variables from TimescaleDB base tables:

| Ingestion Parameter | Data Source | Usage in Simulation |
|---|---|---|
| **Tick Data** | Bid/Ask spreads feed | Feeds the mock order book matching matching criteria |
| **OHLC Data** | Time-series tables | Updates indicator histories (RSI, EMAs) |
| **Volume** | Ingest statistics | Evaluates liquidity constraints and slip models |
| **Open Interest** | Derivatives logs | Identifies market trends and participant commitments |
| **Economic Events** | News registries | Emulates impact response triggers (GDP, jobs data) |
| **News Timeline** | Sentiment feeds | Tests the NLP sentiment scoring strategies |
| **Market Regimes** | Regime Engine cache | Feeds regime status shifts to strategy workers |

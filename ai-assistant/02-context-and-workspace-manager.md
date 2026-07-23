# AI Research Assistant — Context & Workspace manager

> Context Manager details, dynamic workspace trackers, window memory variables, and context resolution loops.

---

## 1. Workspace Awareness Context Resolution

Rather than expecting users to specify the context in every query, the `ContextManager` automatically tracks and resolves active workspace parameters:

```
  [ User workspace Screen ] ──► (Track changes on symbols, timers, indicators)
              │
              ▼
  [ Local Context state payload ]
  - active_page: "CHART_WORKSPACE"
  - symbol: "NIFTY"
  - timeframe: "15m"
  - indicators: ["RSI", "SuperTrend"]
  - active_watchlist: "Futures_Watchlist"
              │
              ▼
  [ Dynamic Prompt Enrichment ] ──► (Injected into LLM context window)
```

---

## 2. Dynamic Context Sources

When fetching context, the engine gathers data from multiple platform sources based on the active session:

| Context Source | Properties Captured | Ingress Endpoint |
|---|---|---|
| **Workspace Chart** | Active symbol, timeframe, visible candle boundaries | WebView Interface |
| **Workspace Indicators** | Active indicators list, parameter configurations | Chart Manager |
| **Portfolio State** | Net asset value, cash holdings, margin usage | Portfolio Engine |
| **Risk Metrics** | Current drawdowns, VaR levels, concentrations | Risk Engine |
| **Option Chain** | Active strike prices, IV values, Open Interest peaks | Derivatives Engine |
| **Strategy & Backtesting** | Active logic outputs, backtest configurations | Strategy Builder |
| **Execution Logs** | Intraday paper trade executions and signals | Matching Engine |

---

## 3. Session & Temporary Workspace Memory

The `MemoryManager` maintains short-term conversational context using Redis:

- **Conversation History**: Tracks the last $N$ turns to maintain continuity.
- **Session Cache**: Caches referenced charts, recently asked questions, and extracted news headlines.
- **Temporary Workspace Memory**: Caches active layout options and visual filters. Personal preferences are not stored in memory to maintain system privacy boundaries.

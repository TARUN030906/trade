# Multi-Agent AI Orchestration Platform — Fault Tolerance

> Circuit breakers, timeout managers, partial failure recovery workflows, and Redis DB 7 caching.

---

## 1. Circuit Breakers & Timeout Policies

To prevent a single slow or crashed AI sub-service (e.g. News Intelligence Engine) from holding up the entire execution queue, the orchestrator surrounds all agent calls with **Circuit Breakers** and strict timeouts.

```
       [ Request to AI Sub-service Agent ]
                       │
                       ▼
       ┌───────────────────────────────┐
       │     Circuit Breaker Proxy     │
       └───────────────┬───────────────┘
                       ├─► Closed State ──► Execute task (normal)
                       ├─► Open State ───► Evacuate task (use fallback)
                       │
                       ▼
     [ Timeout Timer (e.g. hard: 300ms) ]
```

### 1.1 Timeout Deadlines
- **Critical Real-Time (1m analysis)**: Hard timeout at $300$ms.
- **High-Priority (15m analysis)**: Hard timeout at $1.5$ seconds.
- **Background Reports (Daily macro analysis)**: Hard timeout at $10.0$ seconds.

### 1.2 Circuit Breaker States
- **`CLOSED`**: Health checks are green. Rules route normally.
- **`OPEN`**: If a node registers $\ge 5$ consecutive timeouts or socket exceptions, the breaker shifts to **`OPEN`** for a 30-second cooling window. Requests are immediately bypassed with fallback mocks (e.g. historical data or default neutral ratings).
- **`HALF-OPEN`**: After 30 seconds, the breaker directs $10\%$ of tasks as test signals. If they succeed, it shifts back to `CLOSED`.

---

## 2. Partial Failure Recovery Flows

If a downstream analyzer fails while resolving dependencies, the engine executes partial-data fallback strategies:

- **Missing Sentiment Evidence**: The `AggregationHub` sets news sentiment to `NEUTRAL` (weight = 0.0) but proceeds with compiling `Technical` and `Pattern` outputs.
- **Missing Regime context**: Falls back to the latest active cached regime state in Redis DB 6.
- **Aggregated completeness score**: The orchestrator appends a completeness penalty tag, alerting down-level applications that the signal is partially completed.

---

## 3. Orchestration Cache (Redis DB 7)

Stores active agent status tables, lock coordinates, and processing history traces.

- **Key Schema**: `orchestrator:agent:status`
- **Execution Session Tracing**: `orchestrator:session:{execution_id}`
- **TTL Policies**:
  - Live execution tracking sessions: TTL 2 Hours.
  - Heartbeat status charts: TTL 1 Minute.

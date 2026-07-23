# Multi-Agent AI Orchestration Platform — Task & Dependency Manager

> Dynamic priority schedulers, contextual trigger loops, and Directed Acyclic Graph (DAG) executors.

---

## 1. Dynamic Task Priority Manager

The `PriorityManager` dynamically calculates task priority based on system load, current market hours, and price transitions, determining task routing to the worker queues:

```
 [ Ingest Task (e.g. BTC analysis) ]
                 │
                 ▼
     ┌───────────────────────┐
     │    PriorityManager    │
     └───────────┬───────────┘
                 ├─► Market hours multiplier
                 ├─► Breaking news multiplier
                 ├─► User activity multiplier
                 │
                 ▼
       Assigned Priority Level
```

### 1.1 Priority Levels
- **`CRITICAL`**: Real-time margin calls, risk limit violations.
- **`HIGH`**: Real-time ticker analysis (1m, 5m indices) during active market hours, breaking news impact processing.
- **`NORMAL`**: Standard scanning loops, mid-range timeframes (15m, 1h).
- **`LOW`**: Daily indicators, background portfolio stats calculates.
- **`BACKGROUND`**: Historical statistics reports database compaction.

### 1.2 Evaluation Multipliers Formulation
The dynamic priority value ($P_{task}$) determines queue positioning:

$$P_{task} = \text{BaseVal}_{timeframe} \times M_{market\_hours} \times M_{volatility\_spike} \times M_{user\_focus}$$

- **Market Hours Multiplier ($M_{market\_hours}$)**: $1.8$ during active cash session hours; $0.5$ post-market.
- **Volatility Spike Multiplier ($M_{volatility\_spike}$)**: Scales up to $2.0$ if the relative volatility score exceeded pre-set limits ($R_{vol} \ge 2.0$).
- **User Focus Multiplier ($M_{user\_focus}$)**: $1.5$ if the instrument resides on the user's active watchlists.

---

## 2. Directed Acyclic Graph (DAG) Dependency Resolver

Executing complex analysis chains requires step-by-step sequencing. For example, the **Decision Support Engine** cannot run until the **Technical Analysis** and **Pattern Engines** publish their observations.

```
       [ Market Data Ingestion ]
                   │
                   ▼
       [ Technical Analysis ]
        (Depends on: Data)
                   │
       ┌───────────┴───────────┐
       ▼                       ▼
[ Pattern Recognition ]  [ Regime Detector ]
(Depends on: Tech)       (Depends on: Tech)
       │                       │
       └───────────┬───────────┘
                   ▼
       [ Evidence Aggregator ]
    (Depends on: Pattern + Regime)
```

### 2.1 Graph Solver Algorithm
The `DAGResolver` uses topological sorting (Kahn's Algorithm) to determine the execution order:

1. **Calculate In-degrees**: Map the count of incoming dependencies for each task node.
2. **Scan Queue initialization**: Push nodes with `in-degree == 0` into the execution queue (e.g. data ingestion adapters).
3. **Loop Execution**:
   - Once a task finishes, decrease the dependency counter (in-degree) of its downstream nodes.
   - If a downstream node's in-degree drops to `0`, queue it for execution.
4. **Cycle Hazard Protection**: If nodes remain but no nodes have `in-degree == 0`, the resolver throws a `CyclicDependencyException` and terminates execution to prevent deadlock.

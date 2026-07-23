# AI Technical Analysis Engine — Flows & Diagrams

> Dynamic sequences, data flow mappings, and structural class interactions.

---

## 1. Modular Data Flow Network

This diagram maps the path of raw pricing elements through calculation phases to downstream subscribers.

```mermaid
graph TD
    WS[WebSocket Ingestion] -->|Raw Ticks| RedisTick[Redis DB 0 - Tick Cache]
    RedisTick --> Aggregator[Timeframe Aggregator]
    Aggregator -->|Closed 1m / 5m Candle| RedisQueue[Redis Ingest Queue]
    
    subgraph AI Engine calculations
        RedisQueue --> Router[Worker Process Router]
        Router -->|Split by Symbol Hash| Worker[CPU-Pinned Worker Task]
        
        Worker --> CacheFetch[Fetch Prev State - Redis DB 2]
        CacheFetch --> calc1[Run Indicator Plugins]
        calc1 --> calc2[Run 6 Micro-Analyzers]
        calc2 --> CacheSave[Save Updated State - Redis DB 2]
        
        calc2 --> Combine[Evidence Confluence Aggregator]
    end
    
    Combine -->|JSON Payload| Publish[Redis Pub/Sub Channel]
    
    subgraph Subscribers
        Publish -->|Channel: intelligence:*| Overlay[Chart AI Overlays]
        Publish -->|Channel: intelligence:*| Decision[Decision Engine Gateway]
        Publish -->|Channel: intelligence:*| Alert[Live Alerts / Notifications]
    end
```

---

## 2. Dynamic Execution Sequence (Single Bar Processing)

Details the exact timeline of a single closed-candle update.

```mermaid
sequenceDiagram
    participant Queue as Ingestion Queue
    participant Worker as Worker Process
    participant DB2 as Redis DB 2 (Features)
    participant Analyzer as Micro-Analyzers
    participant Agg as EvidenceAggregator
    participant Broker as Redis event bus
    
    Queue->>Worker: Dispatch Closed 5m Bar (NIFTY)
    activate Worker
    Worker->>DB2: Get Prev State (ema_20, rsi_14, swing_points)
    DB2-->>Worker: Return Cached Metrics
    Worker->>Worker: Run Indicator calculations (incremental update)
    Worker->>DB2: Write updated indicator state
    
    Worker->>Analyzer: Concurrently run Trend, Volatility, Momentum, Volume, Structure, S/R
    activate Analyzer
    Analyzer-->>Analyzer: Extract local flags
    Analyzer->>Agg: Return analysis vectors
    deactivate Analyzer
    
    activate Agg
    Agg-->>Agg: Run multi-factor weights equation
    Agg-->>Agg: Compile Supporting vs Conficting Factors
    Agg->>Broker: Publish JSON Intelligence Payload
    deactivate Agg
    deactivate Worker
```

---

## 3. Analyzer Class Relationships

Visualizes the software object layout for the calculation services.

```mermaid
classDiagram
    class MasterRouter {
        +dict worker_pool
        +route_task(BarUpdate task)
    }
    
    class AnalysisWorker {
        +int core_id
        +List plugins
        +run_pipeline(BarUpdate task)
    }
    
    class BaseAnalyzer {
        <<abstract>>
        +analyze(df_indicators)* Dict
    }
    
    class TrendAnalyzer {
        +calculate_adx()
        +analyze(df) Dict
    }
    
    class StructureAnalyzer {
        +find_swings()
        +detect_bos()
        +analyze(df) Dict
    }
    
    class EvidenceAggregator {
        +dict weights_matrix
        +calculate_confluence(analysis_results) Dict
    }
    
    MasterRouter *--> AnalysisWorker
    AnalysisWorker ..> BaseAnalyzer : invokes
    BaseAnalyzer <|-- TrendAnalyzer
    BaseAnalyzer <|-- StructureAnalyzer
    AnalysisWorker ..> EvidenceAggregator : routes to
```

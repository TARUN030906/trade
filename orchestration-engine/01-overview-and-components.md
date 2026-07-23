# Multi-Agent AI Orchestration Platform — Overview & Components

> Central runtime operating system that schedules, dynamically prioritizes, resolves dependencies (DAG), aggregates outputs of independent AI sub-services, and handles partial execution failures.

---

## 1. Engine Topology & Component Diagram

Rather than allowing analyzers to directly invoke each other or daisy-chain calculations, all system modules communicate through the **AI Orchestrator**. This isolates services, allowing developers to refactor the Technical Analysis model without affecting news loaders.

```
                           ┌─────────────────────────┐
                           │      AI Orchestrator    │
                           └────────────┬────────────┘
        ┌───────────────────────────────┼──────────────────────────────┐
        ▼                               ▼                              ▼
┌──────────────┐                ┌──────────────┐                ┌──────────────┐
│  Technical   │                │Pattern Engine│                │ News Engine  │
│   Analysis   │                └──────┬───────┘                └──────┬───────┘
└──────┬───────┘                       │                               │
       │                               ▼                               │
       └────────────────────────► Regime Engine ◄──────────────────────┘
                                       │
                                       ▼
                                Evidence Engine
                                       │
                                       ▼
                               Decision Support
                                       │
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
┌──────────────┐                ┌──────────────┐                ┌──────────────┐
│    Charts    │                │Paper Trading │                │ AI Assistant │
└──────────────┘                └──────────────┘                └──────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-orchestrator/
├── config/                          # Orchestration settings
│   ├── scheduler_config.json        # Execution times and period layouts
│   └── service_registry.json        # Node definitions and endpoints
│
├── src/
│   ├── __init__.py
│   ├── server.py                    # Entrypoint server initialization
│   │
│   ├── registry/                    # Discovery & Node State
│   │   ├── __init__.py
│   │   ├── service_registry.py      # Registry management
│   │   └── heartbeat_monitor.py     # Live heartbeat listener
│   │
│   ├── scheduler/                   # Schedulers & Priority
│   │   ├── __init__.py
│   │   ├── task_scheduler.py        # Process initiator loops
│   │   ├── priority_manager.py      # Dynamic priority weight logic
│   │   └── dag_resolver.py          # Topological sort resolver
│   │
│   ├── aggregator/                  # Context assembler
│   │   ├── aggregation_hub.py       # Merges outputs into single payload
│   │   └── context_manager.py       # Manages workspace contexts
│   │
│   ├── tolerance/                   # Error recovery handler
│   │   ├── __init__.py
│   │   ├── circuit_breaker.py       # Circuit breaker implementations
│   │   └── retry_manager.py         # Retries and backoff loops
│   │
│   ├── caching/                     # Redis controllers
│   │   └── cache_store.py           # Redis DB 7 caching layer
│   │
│   └── queue/                       # Event Bus routers
│       └── orchestrator_bus.py      # Subscribes/Publishes messages
│
└── tests/
    ├── test_dag_resolver.py
    ├── test_priority_manager.py
    └── test_tolerance.py
```

---

## 3. High-Level Process Flow

1. **Register**: Sub-services (Agent Nodes) check in on startup, registering their functional contracts (capabilities, targets, dependencies).
2. **Schedule**: The `TaskScheduler` registers request tokens or interval timers.
3. **Queue & Prioritize**: The `PriorityManager` updates task priority dynamically based on system conditions (e.g. market hours or price volatility).
4. **Resolve graph**: `DAGResolver` runs topological sorting on the dependencies graph.
5. **Execute**: Tasks are dispatched asynchronously using thread pool executors.
6. **Aggregate**: `AggregationHub` collects the sub-results, joining them into a unified payload to publish.
7. **Recover**: If a service times out or crashes, the context remains active, recovering via circuit breakers.

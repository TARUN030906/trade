# Strategy Builder & Execution Framework — Overview & Components

> Visual no-code Strategy Builder and execution framework. Allows users to construct, validate, and execute strategies as Directed Acyclic Graphs (DAGs) without writing complex scripts.

---

## 1. DAG Workflow Topology

Instead of storing strategies as opaque, hard-to-maintain scripts, the framework models them as **Directed Acyclic Graphs (DAGs)**. This approach enables visual editing, version comparisons, automatic validation, and partial optimization re-executions:

```
                              [ Start Node ]
                                     │
                                     ▼
                            [ Market Filter ]
                      (e.g., Symbol sector matching)
                                     │
                                     ▼
                           [ Indicator Condition ]
                        (e.g., RSI crossover check)
                                     │
                                     ▼
                            [ Pattern Block ]
                        (e.g., Doji candlestick)
                                     │
                                     ▼
                             [ Risk Filter ]
                       (e.g., Maximum Drawdown Check)
                                     │
                                     ▼
                            [ Decision Block ]
                      (Evaluate conditions and weights)
                                     │
                                     ▼
                         [ Research Signal Output ]
```

---

## 2. Directory & Domain Project Structure

```
trademind-strategy-engine/
├── config/                          # Default configurations
│   ├── settings.py                  # Engine parameters, plugin paths
│   └── validator_rules.json         # Block validation criteria
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App initialization
│   │
│   ├── workflow/                    # DAG compilation & parsing
│   │   ├── __init__.py
│   │   ├── dag_parser.py            # Parses JSON DAGs into active logic
│   │   └── validator.py             # Validates cycles, missing inputs
│   │
│   ├── nodes/                       # Strategy Nodes implementation
│   │   ├── __init__.py
│   │   ├── base_node.py             # Abstract BaseNode contract
│   │   ├── filters.py               # Market and Risk filter blocks
│   │   ├── conditions.py            # Technical indicator & pattern blocks
│   │   └── actions.py               # Signal, alert, and tracking outputs
│   │
│   ├── execution/                   # Strategy Execution Manager
│   │   ├── __init__.py
│   │   └── execution_manager.py     # Event-driven node evaluator
│   │
│   ├── plugins/                     # Block Marketplace API
│   │   ├── __init__.py
│   │   └── plugin_registry.py       # Manages third-party custom blocks
│   │
│   └── versioning/                  # Revisioning & comparative audits
│       ├── __init__.py
│       └── version_manager.py       # Tracks rollbacks and diff branches
│
└── tests/
    ├── test_dag_parser.py
    └── test_plugin_marketplace.py
```

---

## 3. Core Component Execution Flow

1. **DAG Definitions**: The visual frontend outputs a JSON DAG representing block coordinates and connections.
2. **Compile and Validate**: `validator.py` checks the JSON structure for circular dependencies, unused outputs, and parameter types before execution.
3. **Event-driven Execution**: When the engine receives a tick, the `ExecutionManager` traverses the DAG, executing parent nodes (market filters, indicator calculations) before child nodes (decisions, outputs).
4. **Publish Signal**: If all path conditions pass, the output block publishes a `Research Signal` or `Paper Trading Suggestion` to the event bus.

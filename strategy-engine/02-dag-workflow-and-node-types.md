# Strategy Builder & Execution Framework — DAG Schema & Node Types

> Node schema representations, input/output connections definitions, parameter types validation rules.

---

## 1. DAG Schema Blueprint

The structure of a strategy is represented by a JSON schema. This schema maps block connections, properties, and parameters:

```json
{
  "strategy_id": "strat_90234-92384",
  "name": "RSI Mean Reversion with Trend Filter",
  "version": "1.2.0",
  "nodes": [
    {
      "id": "node_start",
      "type": "START",
      "properties": {"symbols": ["RELIANCE", "TCS"], "timeframe": "15m"}
    },
    {
      "id": "node_regime_filter",
      "type": "REGIME_FILTER",
      "properties": {"allowed_regimes": ["BULL_TREND", "VOLATILE_RANGE"]}
    },
    {
      "id": "node_rsi_condition",
      "type": "INDICATOR_CONDITION",
      "properties": {
        "indicator": "RSI",
        "parameters": {"length": 14},
        "operator": "CROSS_BELOW",
        "threshold": 30.0
      }
    },
    {
      "id": "node_max_drawdown_risk",
      "type": "RISK_FILTER",
      "properties": {"max_drawdown_limit": 5.0}
    },
    {
      "id": "node_decision",
      "type": "DECISION_BLOCK",
      "properties": {"logic": "AND"}
    },
    {
      "id": "node_output",
      "type": "OUTPUT_ACTION",
      "properties": {"action_type": "PAPER_TRADING_SUGGESTION", "direction": "BUY"}
    }
  ],
  "edges": [
    {"from": "node_start", "to": "node_regime_filter"},
    {"from": "node_regime_filter", "to": "node_rsi_condition"},
    {"from": "node_rsi_condition", "to": "node_decision"},
    {"from": "node_max_drawdown_risk", "to": "node_decision"},
    {"from": "node_decision", "to": "node_output"}
  ]
}
```

---

## 2. Ingestion Connectors & Parametric Validations

Each block type implements validation checks to verify input and output parameters before execution.

- **START Node**:
  - Inputs: None. Resolves active symbols list and timeframe configurations.
  - Outputs: Tick stream, candle data arrays.
- **INDICATOR Node**:
  - Inputs: Candle data array.
  - Parameters: Length (Numeric, e.g. `14`), Source Price (Enum: `CLOSE`, `OPEN`, `HIGH`, `LOW`).
  - Outputs: Computed indicator values array.
- **DECISION Node**:
  - Inputs: Boolean signals from parent nodes.
  - Parameters: Logic operator (Enum: `AND`, `OR`, `NOT`).
  - Outputs: Consolidated execution signal (Boolean).
- **RISK Node**:
  - Inputs: Execution signal, current portfolio coordinates.
  - Parameters: Drawdown limit (Numeric), maximum position size (Numeric).
  - Outputs: Approved signal (Boolean).

# Strategy Builder & Execution Framework — Validation & Versioning

> Validation rules, circular dependency checks, version logs databases, and workflow rollbacks.

---

## 1. Validation Pipeline Checks

Before a strategy can run in backtesting or paper trading, the `ValidationEngine` checks the DAG for logical and structural issues:

- **Circular Dependency Detection**: Traces edges to ensure the strategy is a valid DAG with no feedback loops:
  $$\text{Cycle}_{\text{exists}} = \text{Tarjan's Algorithm / DFS Returns Back-Edge}$$
- **Dangling Input Verification**: Verifies that every required input port (e.g. the candle data input for an RSI block) is connected to a parent output.
- **Parametric Bounds Validation**: Checks that configured values are within valid ranges (e.g. RSI length $> 0$, target weight $\ge 0\%$).
- **Unused Block Warnings**: Identifies nodes that are not connected to the final execution path to optimize parsing performance.

---

## 2. Version Control Log Schema

Strategies are versioned to track modifications, rollback changes, and enable auditing in shared workspaces.

```
 [ Strategy Version 1.0.0 ] ──► [ Mod: Change RSI Length to 14 ] ──► [ Version 1.1.0 ]
                                                                             │
                                                                             ▼ (Rollback)
                                                                    [ Restore Version 1.0.0 ]
```

### PostgreSQL Git-Style Schema: `strategy_versions`

| Column Name | Type | Description | Example Value |
|---|---|---|---|
| `version_id` | UUID | Primary Key identifying the version | `v90234-92384-90234` |
| `strategy_id` | UUID | Links to the parent strategy | `s89023-23948-23948` |
| `version_tag` | VARCHAR(16) | SemVer version tag | `1.2.0` |
| `dag_json` | JSONB | The compiled DAG structure | `{"nodes": [...], "edges": [...]}` |
| `author_id` | UUID | User who made the change | `u90234-23948-23490` |
| `commit_msg` | TEXT | Description of changes | `Added RSI mean reversion filter` |
| `approval` | VARCHAR(16) | Strategy approval status | `APPROVED` or `DRAFT` |
| `created_at` | TIMESTAMP | Record creation timestamp | `2026-07-18T10:50:00Z` |

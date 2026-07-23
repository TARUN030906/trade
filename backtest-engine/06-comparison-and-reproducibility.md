# Historical Backtesting & Simulation Platform — Comparison & Reproducibility

> Multi-run comparison schemas, parameter matrices, and reproducibility audit trail files.

---

## 1. Simulation Comparison Engine

The comparison engine allows users to evaluate multiple backtest runs side-by-side:

- **Strategy vs. Strategy**: Compares different trading algorithms (e.g. Mean Reversion vs Trend Following) over the same historical period.
- **Model vs. Model**: Evaluates the performance of different model architectures or versions (e.g. XGBoost v1.2 vs Random Forest v2.0).
- **Parameter Matrix Comparisons**: Compares different parameter configurations (e.g. varying SMA lengths from 10 to 200).
- **Historical Period Comparison**: Compares the same strategy across different market regimes (e.g. 2008 crash vs 2021 bull run) to evaluate consistency.

### Comparison Schema Payload
```json
{
  "comparison_id": "comp_90234-92384",
  "base_run_id": "sim_89023-2394",
  "comparison_runs": [
    {
      "run_id": "sim_89023-2395",
      "difference_parameters": {"sma_length": 50},
      "metrics_delta": {
        "sharpe_change": +0.15,
        "drawdown_change": -2.3,
        "net_return_change": +4.2
      }
    }
  ]
}
```

---

## 2. Reproducibility & Audit Trail Configuration

To guarantee that the exact same dataset and parameters always generate the same execution path, every backtest run generates a **Reproducibility Audit Record**:

### Reproducibility Verification Columns

| Column Name | Type | Description | Example Value |
|---|---|---|---|
| `simulation_id` | UUID | Primary key identifying the test | `s90234-92348-9023` |
| `config_hash` | VARCHAR(64) | SHA-256 hash of parameter configurations | `c2a6bf9...` |
| `data_version_id` | VARCHAR(32) | Version tag of the historical dataset | `v_stock_daily_2026_01` |
| `model_version_id`| VARCHAR(32) | Version tag of the AI models used | `v_trend_xgb_1.4.2` |
| `random_seed` | INTEGER | Seed value for random number generators | `42` |
| `execution_log_hash`| VARCHAR(64)| Hash of all order fills for consistency checking | `e3b0c44...` |

---

## 3. Storage Architecture

Results are stored in a PostgreSQL schema:
- **`simulation_runs`**: Stores metadata, configurations, and summary statistics.
- **`simulation_trades`**: Logs all trade details (fills, slippage, execution timestamps).
- **`simulation_portfolio_history`**: Records periodic portfolio state snapshots (equity, cash, margins) for charting.

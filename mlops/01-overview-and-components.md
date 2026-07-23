# MLOps & Model Lifecycle Platform — Overview & Components

> Centralized model operations coordinator that structures data features, tracks training runs, enforces validation criteria, manages production approvals, and monitors prediction drift.

---

## 1. MLOps Stage Sequence Topology

Rather than allowing models to be pushed directly from research environments to execution servers, every model must pass through a linear **Model Promotion Pipeline**. This ensures reproducibility and auditing for every production model.

```
       ┌────────────────────────┐
       │  Historical Market Data│
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │   Feature Engineering  │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │      Feature Store     │
       │ (Redis DB 2 / Timescale)│
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │    Training Pipeline   │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │   Experiment Tracking  │
       │        (MLflow)        │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │   Validation Pipeline  │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │  Backtesting Simulator │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │ Paper Trading Eval     │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │     Model Registry     │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │    Approval Workflow   │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │  Production Inference  │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │       Monitoring &     │
       │     Drift Detection    │
       └────────────────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-mlops/
├── config/                          # MLOps rules
│   ├── settings.py                  # Drift thresholds, DB credentials
│   └── validation_criteria.json     # Metrices limits (sharpe, accuracy)
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App initialization
│   │
│   ├── feature_store/               # Centralized Feature Store
│   │   ├── __init__.py
│   │   ├── offline_store.py          # TimescaleDB historic read/write
│   │   ├── online_store.py           # Redis DB 2 storage engine
│   │   └── registry.py              # Feature version registry
│   │
│   ├── training/                    # Model Train Pipelines
│   │   ├── __init__.py
│   │   ├── trainer.py               # Generates trained model artifacts
│   │   └── tracking.py              # MLflow experiment log integration
│   │
│   ├── validation/                  # Evaluation & backtest
│   │   ├── __init__.py
│   │   ├── evaluator.py             # Computes metrics (accuracy, sharpe)
│   │   ├── backtest_client.py       # Intersects backtest simulation
│   │   └── paper_evaluator.py       # Tracks live paper execution data
│   │
│   ├── registry/                    # Model Promoters
│   │   ├── __init__.py
│   │   ├── model_registry.py        # Version tracker
│   │   └── approval_workflow.py     # Stage gates control (manual approvals)
│   │
│   └── monitoring/                  # Drift & Performance gauges
│       ├── __init__.py
│       ├── drift_detector.py        # Data and feature drift (PSI, K-S)
│       └── metrics_logger.py        # Inferences metrics (latency, volumes)
│
└── tests/
    ├── test_feature_store.py
    ├── test_backtesting.py
    └── test_drift_detection.py
```

---

## 3. High-Level Ingestion & Lifecycle Flow

1. **Feature ingest**: Raw time-series market variables are normalized and stored in the versioned `FeatureStore`.
2. **Train**: The training pipeline retrieves features from the offline store, tracks parameters in MLflow, and saves trained model weights.
3. **Validate**: Models are evaluated against validation and historical test sets, verifying they meet performance criteria (e.g. Accuracy $\ge 58.0\%$).
4. **Promote**: Validated candidates are promoted from `Research` to `Staging`, and eventually to `Production` after manual approval.
5. **Monitor**: Online monitoring tracking logs latency and predictions drift, automatically triggering rollbacks if performance goes down.

# MLOps & Model Lifecycle Platform — Training & Experimentation

> Model training pipelines, MLflow integration, parameter logging, and artifact management.

---

## 1. Automated Training Pipeline

The training pipeline automates feature collection, preprocessing, model training, metrics logging, and artifact storage.

```
       [ Trigger: Periodic / Manual ]
                     │
                     ▼
       ┌───────────────────────────┐
       │   Feature Ingestion Loop  │
       │    (Retrieve from Offline)│
       └─────────────┬─────────────┘
                     ▼
       ┌───────────────────────────┐
       │     Trainer Algorithm     │
       │     (XGBoost, LSTM, etc)  │
       └─────────────┬─────────────┘
                     ▼
       ┌───────────────────────────┐
       │     MLflow tracking       │
       │    (Parameters & Metrics) │
       └─────────────┬─────────────┘
                     ▼
       Trained Model Artifacts saved (.tar.gz)
```

---

## 2. MLflow Experiment Tracking Integration

All training metadata is logged to an MLflow Tracking Server to ensure auditability and reproducibility.

```python
import mlflow
import mlflow.xgboost
from typing import Dict, Any

class ModelTrainingTracker:
    """
    Interface for tracking training parameters, features, and metrics in MLflow.
    """
    def __init__(self, tracking_uri: str):
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment("AlphaForge_AI_Models")

    def log_training_run(self, 
                         run_name: str, 
                         params: Dict[str, Any], 
                         metrics: Dict[str, float], 
                         dataset_version: str,
                         model_artifact_path: str):
        """
        Logs a single training run to MLflow.
        """
        with mlflow.start_run(run_name=run_name) as run:
            # 1. Log parameters
            mlflow.log_params(params)
            mlflow.log_param("dataset_version", dataset_version)
            
            # 2. Log metrics
            mlflow.log_metrics(metrics)
            
            # 3. Log model artifact
            mlflow.log_artifact(model_artifact_path, artifact_path="model_binary")
            
            return run.info.run_id
```

---

## 3. Experiment Data Fields Layout

Every recorded training run registers the following metadata:

| Meta Field Name | Type | Description | Example Value |
|---|---|---|---|
| `experiment_id` | String | Unique ID of the MLflow experiment | `exp_xgb_trend_01` |
| `dataset_version` | String | Hash tag of training dataset version | `v1.2.0-89ab02` |
| `hyperparameters` | JSON | Key-value pairs of model parameters | `{"max_depth": 6, "lr": 0.05}` |
| `features_list` | Array | List of features used from Feature Store | `["rsi_14", "ema_200_diff"]` |
| `training_duration_sec`| Float | Elapsed time for model training | `184.25` |
| `model_binary_size_bytes`| Integer| Size of output model binary | `4518920` |
| `primary_metric_val` | Float | Final evaluation metric value | `0.62` (Accuracy) |

# MLOps & Model Lifecycle Platform — Testing Strategy

> Pytest validation scripts, model promotion mocks, drift testing, and future extension configurations.

---

## 1. Automated Integration & Testing

The model promotion logic, data drift calculations, and metric validation gates are tested using a regression testing suite built on pytest.

### 1.1 Model Promotion Rule Checks

```python
import pytest
from src.registry.approval_workflow import ModelPromoter

def test_model_promotion_rules_success():
    """
    Given a model validation run that meets all accuracy and performance benchmarks
    When evaluated by the ModelPromoter
    Then the promoter must approve promotion of the model candidate to the 'CANDIDATE' stage.
    """
    promoter = ModelPromoter()
    
    # Mock validation metrics that pass critical thresholds
    mock_metrics_pass = {
        "accuracy": 0.59,             # In-line (threshold >= 0.58)
        "sharpe_ratio": 2.1,          # In-line (threshold >= 1.8)
        "max_drawdown": 8.5,          # In-line (threshold <= 10.0%)
        "inference_latency_ms": 4.5  # In-line (threshold <= 10ms)
    }
    
    # Process promotion request
    is_promoted = promoter.evaluate_promotion("v2.1.0", mock_metrics_pass)
    
    assert is_promoted is True
    assert promoter.get_stage("v2.1.0") == "CANDIDATE"
```

### 1.2 Data Drift Detection Validation

```python
import numpy as np
from src.monitoring.drift_detector import DriftDetector

def test_population_stability_index_drift_calculation():
    """
    Given reference training features and drifted online production features
    When evaluated by the DriftDetector
    Then the calculated PSI must exceed 0.25, triggering a retraining alert.
    """
    detector = DriftDetector()
    
    # Generate mock training features (centered around 0.0)
    training_data = np.random.normal(0, 1, 1000)
    # Generate target production features (shifted to 1.5)
    production_data = np.random.normal(1.5, 1, 1000)
    
    psi_score = detector.calculate_psi(training_data, production_data, bins=10)
    
    # Verify high drift triggers alert
    assert psi_score >= 0.25
    assert detector.should_trigger_retraining(psi_score) is True
```

---

## 2. Platform Extensibility

To register a new model algorithm (e.g. Reinforcement Learning agents or LLM-based news processors):
1. **Extend Abstract Model Interface**: Create a class conforming to the standard model wrapper interface.
2. **Register Performance Criteria**: Define metrics thresholds in validation configurations:
   ```json
   // inside config/validation_criteria.json
   "model_benchmarks": {
     "nifty_lstm_v2": {
       "accuracy_threshold": 0.58,
       "sharpe_threshold": 1.8
     },
     "llm_news_embed_v1": { // Newly registered model type
       "accuracy_threshold": 0.75,
       "sharpe_threshold": 1.2
     }
   }
   ```
3. **Register online/offline features**: Map the new features in the Feature Store metadata directory to ensure consistency across environments.

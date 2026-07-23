# MLOps & Model Lifecycle Platform — Validation & Backtesting

> Calibration metrics, backtesting simulators, validation criteria, and paper trading runs evaluations.

---

## 1. Automated Validation Pipeline

Before a model is stored in the Registry, it goes through a validation process to verify its accuracy and robustness across different scenarios.

```
       New Model Run ID (MLflow)
                   │
                   ▼
     ┌───────────────────────────┐
     │   Validation Pipeline     │
     └─────────────┬─────────────┘
                   ├─► Accuracy & Calibration metrics
                   ├─► Latency & memory consumption tests
                   ├─► Historical Backtesting Simulation
                   │
                   ▼
       Model Validation Status (Pass/Fail)
```

---

## 2. Validation Metrics & Criteria

Models must pass three checks to be registered as valid deployment candidates:

### 2.1 Accuracy Metrics
- **Classification Models**: Accuracy $\ge 58.0\%$, ROC-AUC Score $\ge 0.65$, and Precision $\ge 55.0\%$.
- **Regression Models**: Mean Absolute Error (MAE) must be within $1.5$ standard deviations of the historical benchmark model.

### 2.2 Calibration & Robustness
- **Brier Score**: Measures probability calibration quality (acceptable threshold $\le 0.15$).
- **Stress Test Generalization**: Performance must not degrade by more than $15\%$ when evaluated on data from different market regimes (e.g. testing a bullish model in a high-volatility bear regime).

### 2.3 Operational Latency Limits
- **Inference Latency**: 99th percentile inference execution time must remain under $10.0$ milliseconds.
- **Memory Footprint**: Memory usage under concurrent load must remain under $200.0$ MB RAM.

---

## 3. Backtesting Integration Sequence

The validation pipeline integrates directly with the historical simulation backticker service.

```
  [ Validation Runner ] ──── (1) Request simulation run ───► [ Simulator Client ]
           ▲                                                        │
           │                                                        ▼
           │                                                [ Load Hist Data ]
           │                                                        │
           │                                                        ▼
           │                                                [ Run Simulator ]
           │                                                        │
           │                                                        ▼
           └──────────── (2) Return Sharpe & Max Drawdown ──────────┘
```

- **Simulation criteria**: The model is evaluated on a 1-year historical window.
  - **Pass Threshold**: Sharpe Ratio $\ge 1.8$ and Maximum Drawdown $\le 10.0\%$.
- **Paper Trading Comparison**: If the model passes historical testing, it is deployed to a paper trading sandbox for 500 sessions. If paper trading metrics match backtest metrics within $10\%$ (confirming no statistical leakage), the model is flagged as a production candidate.

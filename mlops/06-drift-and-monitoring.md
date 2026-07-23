# MLOps & Model Lifecycle Platform — Drift & Monitoring

> Data drift formulas, PSI metrics, relative target tracking, and Prometheus online monitoring telemetry.

---

## 1. Mathematical Drift Detection Models

As market conditions change, the statistical distribution of features can drift relative to the training dataset. The `DriftDetector` computes drift indicators on both features and model predictions.

```
       [ Live Features Stream ]        [ Historical Features baseline ]
                  │                                   │
                  └─────────────────┬─────────────────┘
                                    ▼
                         [ Compute Data Drift ]
                         ├─► Population Stability Index (PSI)
                         ├─► Kolmogorov-Smirnov (K-S)
                                    │
                                    ▼
                      Drift Score Metric (Alert if threshold exceeded)
```

### 1.1 Population Stability Index ($PSI$)
Measures structural drift between target training features ($T$) and incoming production features ($P$) split across $k$ bins:

$$PSI = \sum_{i=1}^{k} \left( P_i - T_i \right) \times \ln\left(\frac{P_i}{T_i}\right)$$

- **$PSI < 0.10$**: No significant drift. Mode remains stable.
- **$0.10 \le PSI < 0.25$**: Moderate shift detected. Triggers a warn notice to MLflow registries.
- **$PSI \ge 0.25$**: High shift detected. Triggers an automated model retraining run.

### 1.2 Kolmogorov-Smirnov (K-S) Test
Evaluates data distribution deviations. We reject the null hypothesis that production features match the training distribution if the p-value slips below $0.05$:

$$D_{n, m} = \sup_{x} |F_{1, n}(x) - F_{2, m}(x)|$$

---

## 2. Online Inference Metrics Telemetry

The MLOps platform records inference performance metrics, exposing them on port `8007` for Prometheus scraping.

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `mlops_inference_latency_ms` | Histogram | `model_name, version` | Quantile latency of predictions |
| `mlops_prediction_volume` | Counter | `model_name` | Total prediction counts |
| `mlops_confidence_drift_psi` | Gauge | `model_name, version` | Current PSI score of prediction confidence |
| `mlops_failure_rate` | Counter | `model_name` | Prediction error counts |
| `mlops_memory_rss_bytes` | Gauge | `node` | Memory usage of the inference engine |
| `mlops_cpu_usage` | Gauge | `node` | CPU utilization of the inference engine |

If a metric violates configured SLAs (e.g. latency exceeds $15.0$ms), the engine generates a pager warning: *“Inference latencies exceeded limit threshold for model v2.1.0.”*

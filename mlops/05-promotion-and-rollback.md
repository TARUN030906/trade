# MLOps & Model Lifecycle Platform — Promotion & Rollback

> Lifecycle promotion stages, manual gates controls, rollback triggers, and A/B test routing.

---

## 1. Model Lifecycle Promotion Workflow

To ensure stability, models progress through a structured sequence of lifecycle stages:

```
  [ Research ] ──► [ Validation ] ──► [ Candidate ] ──► [ Staging ] ──► [ Production ]
                                                                             │
                      ┌──────────────────────────────────────────────────────┘
                      ▼
                 [ Archived ]
```

- **Lifecycle Stages**:
  - **`RESEARCH`**: Initial model training state. Artifacts are logged to MLflow experiments.
  - **`VALIDATION`**: Checked by accuracy and latency validation runners.
  - **`CANDIDATE`**: Model has passed testing criteria and is ready for staging.
  - **`STAGING`**: Deployed to the paper trading sandbox environment.
  - **`PRODUCTION`**: Active model serving live prediction streams. Requires manual approval.
  - **`ARCHIVED`**: Deprecated models. Kept for historical reference only.

---

## 2. Promotion Approval & Audit Logs

Promoting a model to `Production` requires a manual sign-off by a lead researcher. The approval event is recorded in the **MLOps Audit Log**:

```json
{
  "event_id": "audit_promo_9082",
  "model_name": "NIFTY_Trend_XGBoost",
  "model_version": "v2.1.0",
  "promoted_by": "lead_quant_analyst",
  "timestamp": "2026-07-18T10:45:00Z",
  "evaluation_metrics": {
    "sharpe_ratio": 2.1,
    "max_drawdown": 8.4,
    "validation_accuracy": 61.2
  },
  "rationale": "Model v2.1.0 outperforms the previous baseline by +2.4% in validation accuracy and successfully completed a 15-day paper trading simulation."
}
```

---

## 3. Automated Rollback Triggers

If a production model's performance degrades, the system initiates an automated rollback to the previous stable baseline:

```
 [ Production Model Predictions ] ──► [ Real-Time Evaluation ]
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │    Performance Drift  │
                                    │       Identified      │
                                    └───────────┬───────────┘
                                                ├─► Sharpe drops below 1.2
                                                ├─► Error rate >= 2.0%
                                                │
                                                ▼
                                 [ Automated Rollback Trigger ]
                                 - Promotes previous v2.0.0
                                 - Alerts engineering team
```

---

## 4. A/B Testing & Traffic Splitting

The platform supports deploying multiple production models concurrently, split by traffic volume, to compare live performance:

- **Traffic Routing**:
  - **Model A (Baseline - 80% weight)**: Standard production model.
  - **Model B (Challenger - 20% weight)**: New candidate model.
- **Evaluation Loop**: The Decision Support Engine tracks the performance of both models over 1,000 requests, automatically promoting the challenger if it exhibits statically significant improvement.

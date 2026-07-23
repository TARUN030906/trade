# DevOps & Infrastructure — CI/CD & Deployments

> CI validations pipelines, Blue-Green/Canary deployment profiles, and automated rollback strategies.

---

## 1. CI/CD Pipeline Stages

Our GitHub Actions workflow enforces verification gates to construct and register artifacts securely:

```
  [ Commit Push / PR Open ]
             │
             ▼
  ┌────────────────────────────────────────────────────────┐
  │                 Pipeline Ingress Gates                 │
  │  ┌────────────────────┐ ┌────────────────────┐         │
  │  │   Static Analysis  │ │ Dependency Scanner │         │
  │  │ - Ruff (Python)    │ │ - Safety (Vulns)   │         │
  │  │ - ESLint (TS)      │ │ - npm audit        │         │
  │  └─────────┬──────────┘ └─────────┬──────────┘         │
  └────────────┼──────────────────────┴────────────────────┘
               ▼ (Passes Quality checks?)
  ┌────────────────────────────────────────────────────────┐
  │                 Automated Tests Matrix                 │
  │  ┌────────────────────┐ ┌────────────────────┐         │
  │  │     Unit Tests     │ │ Integration Tests  │         │
  │  │ - pytest (backend) │ │ - Docker-compose   │         │
  │  │ - Jest (frontend)  │ │   services sandbox │         │
  │  └────────────────────┘ └────────────────────┘         │
  └────────────────────────┬───────────────────────────────┘
                           ▼ (Tests Pass?)
  ┌────────────────────────────────────────────────────────┐
  │                   Compiles Containers                  │
  │  - Build Docker Images using BuildKit                  │
  │  - Scan images for vulnerabilities (Trivy)             │
  │  - Push image artifacts to secure Container Registry   │
  └────────────────────────┬───────────────────────────────┘
                           ▼
  [ Deploy to target clusters (Staging -> Production) ]
```

---

## 2. Canary Deployment Strategy

To deploy updates to production with zero downtime, the platform uses a **Canary Deployment** pattern managed by a service mesh or ingress controller:

- **Phase 1 (1% Traffic)**: Route $1\%$ of customer traffic to the updated service version.
- **Phase 2 (10% Traffic)**: If error rates don't spike within 1 hour, increase routing to $10\%$.
- **Phase 3 (100% Traffic)**: Broaden distribution gradually over 3 hours until all traffic is routed to the new version.

---

## 3. Automated Rollback Protocol

An automated rollback is triggered if the monitoring stack detects stability issues in the canary version:

$$\text{Trigger Rollback} \Longleftrightarrow \text{Error Rate} > 1.0\% \quad \lor \quad \text{P99 Latency} > 500\text{ms}$$

### Rollback Process
1. The Prometheus alerting engine detects metric threshold violations and publishes a `DeploymentFailed` event.
2. The Deployment Manager intercepts the event, immediately routes $100\%$ of traffic back to the stable container version, and alerts the engineering support team.
3. The failed canary container is isolated to capture logs for debugging before being shut down.

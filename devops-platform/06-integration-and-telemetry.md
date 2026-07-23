# DevOps & Infrastructure — Integration & Telemetry

> Event bus pipelines subscriptions, Redis DB 17 monitoring caches layout, and Prometheus telemetry metrics.

---

## 1. Event Bus Integrations

The `DevOpsPlatform` monitors deployment, infrastructure, and health events across the cluster:

- **Incoming Subscriptions**:
  - `infrastructure:health:states`: Ingests container and service health checks status logs.
  - `monitoring:alerts:triggered`: Ingests runtime alerts to trigger automated routing containment updates.
- **Outgoing Publications**:
  - `devops:deploy:log`: Dispatches deployments progress updates to the developer logs dashboard.
  - `devops:incident:trigger`: Dispatches container failovers and host issues alerts to pager channels.

---

## 2. In-Memory Active Cache Layout (Redis DB 17)

Temporary cluster indicators and lockouts are stored in **Redis DB 17 (DevOps Monitor)**:

- **Circuit Breaker Status Hash**: `devops:circuit:state:{service_name}`
  - Fields: `status` ("CLOSED", "OPEN", "HALF-OPEN"), `failure_count`, `last_state_change_time`.
- **Canary Traffic Split Key**: `devops:deploy:canary:{deploy_id}`
  - Hash tracking the target canary version and active routing split ratio (e.g. `split_pct: 10`).
- **Autoscaler Load Metrics Cache**: `devops:autoscale:metrics:{node_id}`
  - String value monitoring recently calculated CPU/RAM averages to prevent autoscaler flapping. Expires in 5 minutes.
- **Deployment Lock Key**: `devops:deploy:lock`
  - Distributed lock to prevent developers from running concurrent deployments to the same namespace.

---

## 3. Telemetry Monitoring Dashboards

Metrics are exposed on port `8017` for Prometheus scraping, allowing Grafana to track pipeline metrics:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `devops_pipeline_duration_sec` | Histogram | `stage, status`| Code compilation and test suite duration time |
| `devops_deployment_duration_sec`| Histogram | `deploy_type` | Rollout execution time |
| `devops_canary_error_rate_pct` | Gauge | `service_name` | Errors percentage in canary containers |
| `devops_autoscaling_replicas` | Gauge | `deployment_id`| Count of active pods running in the target cluster |
| `devops_backup_duration_sec` | Histogram | `backup_type` | Duration of full snapshots and WAL compression |
| `devops_cpu_utilization` | Gauge | `node_id` | Host CPU usage percentage |
| `devops_memory_rss_bytes` | Gauge | `node_id` | Host RAM usage in bytes |

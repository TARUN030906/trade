# Testing, QA, Documentation, & Engineering — Integration & Telemetry

> Event bus pipelines, Redis DB 18 caches layouts, and Prometheus engineering excellence metrics.

---

## 1. Event Bus Integrations

The `EngineeringPlatform` gathers quality metrics and testing results from execution triggers:

- **Incoming Subscriptions**:
  - `devops:deploy:completed`: Triggers documentation link verification checks.
  - `test:run:finished`: Ingests test coverage and success statistics.
  - `qa:gate:failed`: Ingests quality gate failures to notify developer dashboards.
- **Outgoing Publications**:
  - `qa:standards:violation`: Published when a service fails to meet coverage, linting, or complexity thresholds.

---

## 2. In-Memory Active Cache Layout (Redis DB 18)

Quality metrics and verification locks are stored in **Redis DB 18 (Engineering Platform Cache)**:

- **Quality Scoreboard Hash**: `qa:metrics:{service_name}`
  - Fields: `last_coverage_pct`, `complexity_limit_violations`, `lint_errors`, `timestamp`.
- **API Drift Schema Registry Hash**: `qa:schemas:drift:{service_name}`
  - Logs detected discrepancies between generated OpenAPI specs and active code implementations.
- **Verification Run Lock Key**: `qa:run:lock`
  - Lock ensuring that verify processes are not run concurrently on local staging targets.

---

## 3. Telemetry Monitoring Dashboards

Metrics are exposed on port `8018` for Prometheus scraping to track engineering standards in Grafana:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `qa_test_success_rate_pct` | Gauge | `test_type` | Percentage of passing unit, integration, and E2E tests |
| `qa_code_coverage_pct` | Gauge | `service_name` | Test coverage percentage per service |
| `qa_mccabe_complexity_violations` | Gauge | `service_name` | Count of functions exceeding target complexity limits |
| `qa_doc_freshness_days` | Gauge | `doc_type` | Number of days since the documentation was updated |
| `qa_gate_status` | Gauge | `gate_name, env`| Binary status ($0 = \text{failed}, 1 = \text{passed}$) of quality gates |
| `qa_cpu_utilization` | Gauge | `node_id` | CPU usage of QA validation runners |
| `qa_memory_rss_bytes` | Gauge | `node_id` | Memory usage of QA validation runners |

# Multi-Agent AI Orchestration Platform — Integration & Telemetry

> Event bus routing channels, service authorization security, and Prometheus monitoring metrics.

---

## 1. Event Bus Coordination Channels

Because the orchestrator sits at the center of all services, it coordinates communication between the event channels.

- **Orchestration Command Channel**: `orchestration:trigger`
  - Input commands for the scheduler to trigger ad-hoc analysis.
- **Orchestration Event Logs**: `orchestration:events`
  - Real-time logging channel where the platform publishes execution steps, timeouts, and heartbeat failures.
- **Finished Output Channel**: `orchestration:intelligence`
  - Unified Intelligence payload is broadcast here for consumption by the UI, Chat, or Paper Trading engines.

---

## 2. Service Authentication & Authorization

To prevent unauthorized services from registering or poisoning the intelligence feed:

- **JWT Token Validation**: Node registration requests must include a valid JWT token signed by the central Auth service.
- **Scope Verification**: Each node is restricted to its designated role. For example, a `news_engine` service is authorized to publish to `news:raw` but cannot write to `regime:status`.

---

## 3. Operational Monitoring Telemetry

Exposes telemetry metrics on port `8006`:

### Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `orchestrator_task_execution_ms` | Histogram | `agent_type, priority` | Duration for tasks to run, from queueing to completion |
| `orchestrator_agent_heartbeats` | Counter | `service_id, status` | Total heartbeats received |
| `orchestrator_circuit_breaker_transitions` | Counter| `service_id, state` | Circuit breaker state changes (`OPEN`, `CLOSED`, `HALF-OPEN`) |
| `orchestrator_queue_backlog` | Gauge | `priority_level` | Count of tasks waiting in scheduler queues |
| `orchestrator_task_timeouts_total` | Counter | `service_id` | Cumulative count of task execution timeouts |
| `orchestrator_cpu_usage` | Gauge | `node_id` | CPU usage of orchestration process |
| `orchestrator_memory_rss_bytes` | Gauge | `node_id` | Memory workspace gauge |

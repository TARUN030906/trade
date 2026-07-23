# DevOps & Infrastructure — Monitoring & Observability

> Observability framework spanning logs, metrics, and distributed tracing.

---

## 1. Metrics Platform (Prometheus Configuration)

Metrics are collected using Prometheus pulling from microservices `metrics/` endpoints:

- **API/Sockets Latency**: Tracks router turnaround and WebSocket packet durations.
- **Database Processing**: Measures TimescaleDB queries and index performance.
- **AI Pipelines**: Tracks model response generation time and prompt token sizes.
- **Queue Backpressure**: Monitors Redis stream backlog and RabbitMQ queues depth.

```
  [ gRPC / REST API ] ──(Exposes metrics)──► [ Prometheus Scraper ]
                                                    │
                                                    ▼
                                           [ Grafana Dashboard ]
```

---

## 2. Centralized Logging (Structured JSON)

Applications output logs in a structured JSON layout, making it easy for collectors to parse and index:

```json
{
  "timestamp": "2026-07-18T16:00:00Z",
  "level": "ERROR",
  "service": "portfolio-engine",
  "trace_id": "8a9b2c3d4e5f6a7b",
  "message": "Failed to update cash balance due to connection timeout",
  "context": {
    "user_id": "usr_78912",
    "db_host": "db-primary.private.net",
    "retry_attempt": 3
  }
}
```
- **Context Filtering**: Sensitive fields (e.g. passwords, secrets, token keys, or AI prompt text) are automatically sanitized and stripped before write blocks.

---

## 3. Distributed Tracing (Jaeger / OpenTelemetry)

To profile requests across microservices:
- **Trace Context Propagation**: A `traceparent` HTTP/gRPC header is injected by the API Gateway and propagated through every downstream dependency.
- **Spans Instrumentations**: Captures execution steps (e.g. Gateway -> Router -> Database query -> AI Analyzer API) as sub-spans with execution times. Performance bottlenecks are visualized in the Jaeger dashboard to simplify debugging.

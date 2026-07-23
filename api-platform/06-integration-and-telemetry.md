# API Platform & Gateway — Integration & Telemetry

> Event bus integrations, Redis DB 16 cache rate limiter key layouts, and Prometheus metrics telemetry.

---

## 1. Event Bus Integrations

The `APIPlatform` routes and transforms message streams between internal engines and client endpoints:

- **Incoming Subscriptions**:
  - `screener:alerts:active`: Ingests alerts to forward to active WebSocket client connections.
  - `portfolio:updates`: Ingests portfolio metrics to update user dashboards.
  - `backtest:completed`: Triggers the Webhook Dispatcher to notify external client integrations.
- **Outgoing Publications**:
  - `api:request:log`: Publishes API logs patterns to database analytics recorders.
  - `gateway:security:block`: Publishes IP addresses showing suspicious traffic patterns to firewall routers.

---

## 2. In-Memory Active Cache Layout (Redis DB 16)

Session, API schemas, and rate limits are managed in **Redis DB 16 (API Platform Cache)**:

- **OAuth State Key**: `api:oauth:state:{state_uuid}`
  - String tracker storing the state parameter during OAuth redirection flows. Expires in 10 minutes.
- **Rate-Limiter Window Key**: `api:rate:{api_key}:{minute_timestamp}`
  - Counter tracking API requests per key per minute. If requests exceed configured limits, subsequent requests are blocked.
- **Schema Contracts Key**: `api:schema:{version}:{filename}`
  - String value storing the raw schema config to enable fast request validation bypass checks.
- **Active WebSocket Connections**: `api:ws:clients:{channel_name}`
  - Set of active WebSocket client connections registered to catch streaming payloads.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8016` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `api_gateway_latency_ms` | Histogram | `route, method` | Total turnaround time inside the API Gateway reverse proxy |
| `api_request_volume_total`| Counter | `status_code` | Total API requests processed by the platform |
| `api_websocket_connections` | Gauge | `state` | Total active WebSocket tunnels |
| `api_webhook_delivery_ms` | Histogram | `event_type` | Delivery response latency for outbound webhook posts |
| `api_rate_limit_blocked_total`| Counter | `api_key` | Total requests rejected due to rate-limit triggers |
| `api_cpu_utilization` | Gauge | `node_id` | CPU usage of API gateway processes |
| `api_memory_rss_bytes` | Gauge | `node_id` | Memory usage of API gateway processes |

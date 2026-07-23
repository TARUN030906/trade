# Identity & Workspace Platform — Integration & Telemetry

> Event bus integrations, Redis DB 15 active cache key formats, and Prometheus telemetry metrics.

---

## 1. Event Bus Integrations

The `IdentityPlatform` coordinates security and session streams via the Event Bus:

- **Incoming Subscriptions**:
  - `audit:logs:write`: Ingests operational alerts and action items for persistence routing.
- **Outgoing Publications**:
  - `security:events`: Dispatches domain security logs (e.g., `UserRegistered`, `SessionStarted`).
  - `security:audit:record`: Publishes verified logs payloads to database storage processes.

---

## 2. In-Memory Active Cache Layout (Redis DB 15)

Active tokens and cache keys are stored in **Redis DB 15 (Security & Workspace Cache)**:

- **Session Authorization Set**: `security:session:active:{identity_id}`
  - Set of active token IDs linked to a user. Used to lookup and revoke sessions quickly.
- **Revoked Token Blacklist**: `security:token:blacklist:{jwt_jti}`
  - String value set to `1` with a TTL matching the token's remaining lifetime. Used to black-list logged-out tokens.
- **Workspace Layout Cache**: `security:workspace:active:{workspace_id}`
  - Hash storing the current workspace's parsed layout and active watchlists.
- **Rate Limit Hits counter**: `security:ratelimit:{ip_address}`
  - Counter tracking recent connection attempts. Resets every 60 seconds.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8015` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `security_auth_duration_ms` | Histogram | `method` | Time taken to authenticate credentials or OAuth codes |
| `security_rbac_check_duration_us` | Histogram | `action` | Latency to resolve and authorize user permissions |
| `security_failed_logins_total` | Counter | `reason, ip` | Total failed login attempts |
| `security_active_sessions` | Gauge | `device_type` | Total concurrent active sessions |
| `security_workspace_creation_ms` | Histogram | `owner_type`| Processing time to allocate workspace environments |
| `security_cpu_utilization` | Gauge | `node_id` | CPU usage of identity engine processes |
| `security_memory_rss_bytes` | Gauge | `node_id` | Memory usage of identity engine processes |

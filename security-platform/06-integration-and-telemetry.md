# Security, Privacy, Compliance, & Governance Platform — Integration & Telemetry

> Event bus integrations, Redis DB 15 caches keys details, and Prometheus security telemetry metrics.

---

## 1. Event Bus Integrations

The `SecurityPlatform` subscribes to and publishes security-related events across the platform:

- **Incoming Subscriptions**:
  - `security:auth:event`: Ingests active authentication events (e.g. login failures) to run threat detection rules.
  - `security:audit:event`: Ingests system actions for immutable storage in the audit trail.
- **Outgoing Publications**:
  - `security:alerts:incident`: Publishes critical security violations (e.g. brute force triggers) to administrator screens and pager systems.
  - `compliance:events:deletion`: Broadcasts account deletion notifications to user workspaces and data scrubbers.

---

## 2. In-Memory Active Cache Layout (Redis DB 15)

Active containment rules and threat indices are cached in **Redis DB 15 (Security Platform Cache)**:

- **IP Blacklist Set**: `security:blacklist:ips`
  - Set of blocked IP addresses. Traffic from these IPs is dropped at the reverse proxy.
- **Brute Force Tracker**: `security:brute:{email_hash}`
  - Counter tracking recent failed login attempts. Automatically expires after 15 minutes.
- **Token Validity Map**: `security:token:valid:{jwt_jti}`
  - Key-value store tracking active token validity to catch token revocations.
- **Incident Escalation List**: `security:incidents:active`
  - List of active security tickets waiting for review.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8015` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `security_failed_logins_total` | Counter | `reason, ip` | Total aborted authentication trials counts |
| `security_unauthorized_access_total`| Counter | `target_endpoint` | Access attempts blocked by the RBAC validator |
| `security_incidents_active_count` | Gauge | `severity` | Total active threat mitigation events |
| `security_key_rotation_time_sec` | Gauge | `key_type` | Duration since the last key rotation event |
| `security_audit_integrity_status` | Gauge | `node_id` | Status of checksum validations on audit database partitions |
| `security_cpu_utilization` | Gauge | `node_id` | CPU usage of security engine workers |
| `security_memory_rss_bytes` | Gauge | `node_id` | Memory usage of security engine workers |

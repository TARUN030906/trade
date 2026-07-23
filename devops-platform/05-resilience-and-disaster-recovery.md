# DevOps & Infrastructure — Resilience & Disaster Recovery

> Circuit breakers designs, horizontal self-healing scalers, backup schedules, and replication models.

---

## 1. System Resilience Design

TradeMind AI implements resilience patterns to maintain service availability during outages:

- **Circuit Breaker Pattern**: If a downstream service (e.g. Broker API) returns errors or times out on consecutive requests:
  - The circuit transitions to **Open** state.
  - Future calls fail fast instantly. The platform falls back to cached data or returns a graceful status payload: `{"status": "degraded", "message": "Broker queries temporarily offline"}`.
  - After a 60-second cooldown, the circuit transitions to **Half-Open** state, sending a single test request to check service status. If it succeeds, the circuit returns to **Closed** (normal) operation.
- **Graceful Shutdown**: Microservices intercept shutdown signals (`SIGTERM`), complete processing active requests, flush telemetry buffers, close database connection pools, and exit within a 15-second grace period.

```
                    ┌───────► [ Closed State ] ◄───────┐
                    │            (Normal)              │
      Consecutive   │                                  │ Test Request
      Failures >= 5 │                                  │ Succeeds
                    ▼                                  │
              [ Open State ] ──────────────► [ Half-Open State ]
               (Fail Fast)     Cooldown       (Test Connection)
                               Expired (60s)
```

---

## 2. Horizontal Scaling & Auto-scaling Rules

Kubernetes Horizontal Pod Autoscalers (HPA) scale container instances up or down based on workload metrics:

- **API Gateway & REST Router**: Scales based on CPU usage:
  $$\text{Scale Target} \Longleftrightarrow \text{Average CPU Load} > 75\%$$
- **Market Data Streaming Collector**: Scales based on memory usage:
  $$\text{Scale Target} \Longleftrightarrow \text{Average RAM Usage} > 80\%$$
- **AI Analytics Workers**: Scales based on Redis queue depth:
  $$\text{Scale Target} \Longleftrightarrow \text{Queue Depth} > 1500 \text{ items}$$

---

## 3. Database Backup & Point-in-Time Recovery (PITR)

- **Continuous WAL Archiving**: Database write-ahead logs (WAL) are continuously archived and streamed to secure, offline object storage.
- **Daily Full Backups**: Full database snapshots are taken daily at 01:00 UTC during low-traffic periods.
- **Point-in-Time Recovery (PITR)**: By combining daily full backups with the WAL archive, administrators can restore the database state to any specific timestamp within the retention window (e.g., restoring to 2 seconds before a database outage).

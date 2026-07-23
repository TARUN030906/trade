# TradeMind AI — Operational, Backup & Scaling Strategy

> Database Operations, High Availability, Backups, Query Optimizations, and Future Scalability

---

## 1. High Availability & Disaster Recovery

### RTO & RPO Targets

- **Recovery Time Objective (RTO)**: < 5 minutes (for failover), < 1 hour (for major disaster backup restore)
- **Recovery Point Objective (RPO)**: < 10 seconds (for failover), < 1 hour (for disaster recovery restore)

### Replication Architecture

```mermaid
graph TD
    Primary["PostgreSQL/TimescaleDB Primary (Write Node)"]
    Replica1["Hot Standby Replica 1 (Read-Only, Synchronous)"]
    Replica2["Hot Standby Replica 2 (Read-Only, Asynchronous)"]
    S3["AWS S3 / Cloud Storage (WAL & Backups)"]

    Primary -->|"Streaming Replication (Sync)"| Replica1
    Primary -->|"Streaming Replication (Async)"| Replica2
    Primary -->|"Continuous WAL Archiving"| S3
    S3 -->|"Point-in-Time Recovery"| DisasterRecovery["Disaster Recovery Node"]

    subgraph "Local AZ"
        Primary
        Replica1
    end
    subgraph "Remote AZ / Region"
        Replica2
    end
```

- **Streaming Replication**:
  - Maintained with pg_auto_failover or Patroni with Consul/etcd.
  - Replica 1 is in the same Availability Zone (AZ) and is **synchronous** to ensure zero data loss (`synchronous_commit = on` or `remote_write`).
  - Replica 2 is in a separate region/AZ and is **asynchronous** to avoid cross-region network latency bottlenecks.
- **Connection Pools**:
  - PgBouncer runs in `transaction` mode on port 5432.
  - Ports split: Writes to Primary (port 5432), Reads distributed to Replicas (port 5433).

---

## 2. Backup Strategy

We leverage **WAL-G** (successor to WAL-E) for physical backups and point-in-time recovery (PITR) to secure store (AWS S3 / MinIO).

### Backup Schedule

| Backup Type | Frequency | Execution | Retention | Encryption |
|---|---|---|---|---|
| **Base Backup** | Weekly (Sunday 02:00 IST) | `wal-g backup-push` | 4 weeks | AES-256 (KMS) |
| **Incremental Backup** | Daily (Mon-Sat 02:00 IST) | `wal-g backup-push --reuse` | 14 days | AES-256 (KMS) |
| **WAL Archiving** | Continuous | `archive_command = 'wal-g wal-push %p'` | 14 days | AES-256 (KMS) |
| **Logical Backup (pg_dump)** | Daily (03:00 IST) | Core schema tables only | 30 days | Gzip + custom |

### Archive & Retention Rules

- Ticks and OHLCV data are **recomputed** if lost using secondary data feeds, so they are excluded from the nightly logical dump to keep dumps small (< 5GB).
- Only the `core`, `trading`, `ai` metadata, and `strategy` schemas are dumped logically.
- Base backups are stored in a cold vault (Glacier) for 1 year before automatic pruning via S3 lifecycle policies.

---

## 3. Disaster Recovery Plan (Runbook)

### Case A: Primary Node Failure (Auto-Failover)
1. Patroni detects primary node loss (heartbeat timeout: 10s).
2. Leader key in etcd is revoked.
3. Synchronous Hot Standby (Replica 1) is promoted to Primary.
4. PgBouncer router updates its target IP to point to the new Primary.
5. Notification triggered to telemetry Slack/Opsgenie.

### Case B: Region Outage / Secondary Recovery (System Restore)
1. Deploy a clean Postgres+TimescaleDB server in the secondary region.
2. Initialize from the latest Base Backup:
   ```bash
   wal-g backup-fetch /var/lib/postgresql/data LATEST
   ```
3. Generate a `recovery.signal` file containing the target recovery time (Point-in-Time Recovery):
   ```ini
   restore_command = 'wal-g wal-fetch "%f" "%p"'
   recovery_target_time = '2026-07-18 15:50:00+05:30'
   ```
4. Start the database service. Postgres will replay WALs until the target timestamp, then open for read-write.

---

## 4. Query & System Optimizations

### 4.1 Write Paths (Ingest Optimizations)

- **Unlogged Tables for Temporaries**: Use `UNLOGGED` tables for intermediate ETL/feature engineering to prevent WAL write overhead.
- **Increase WAL Buffers**:
  ```ini
  shared_buffers = 32GB # 25% of 128GB node
  wal_buffers = 64MB
  max_wal_size = 32GB
  min_wal_size = 4GB
  checkpoint_completion_target = 0.9
  ```
- **TimescaleDB Ingest batching**: Ingest market feed in micro-batches (e.g. 50ms buffers or 1000 items) using Python's `asyncpg` with custom multi-row insert statements:
  ```sql
  INSERT INTO ts.tick_data (time, instrument_id, symbol, ltp, volume, trade_volume) VALUES ($1, $2, $3, $4, $5, $6), (...);
  ```

### 4.2 Read Paths (Query Tuning)

- **Prepared Statements**: Used in FastAPI endpoints (`asyncpg`) to avoid query planning cost for hot paths.
- **Index Optimization**:
  - GIN indexes on JSONB configuration/conditions fields (`strategies.entry_conditions`).
  - Trigram indexes for symbol searching.
- **Partition Pruning**:
  - Postgres parameter `enable_partition_pruning = on` is verified active.
  - Queries must include a `time` filter (e.g., `time > NOW() - INTERVAL '30 days'`) to ensure TimescaleDB does not scan irrelevant chunks.
- **Vacuum Settings**:
  ```ini
  autovacuum_max_workers = 8
  autovacuum_vacuum_scale_factor = 0.05
  autovacuum_analyze_scale_factor = 0.02
  vacuum_cost_limit = 2000
  ```

---

## 5. Future Scaling Strategy (Up to 1 Billion Ticks/Day)

```mermaid
graph TD
    Client[FastAPI / WebSockets] --> DBProxy[PgBouncer / HAProxy Routing Layer]
    
    subgraph "Sharded Relational Cluster"
        DBProxy -->|write/read core| PG_Core_Primary[PG Core Primary]
        PG_Core_Primary -->|replica| PG_Core_Replica[PG Core Replica]
    end

    subgraph "TimescaleDB Multi-Node Cluster"
        DBProxy -->|write/read time-series| TS_AccessNode[TimescaleDB Access Node]
        TS_AccessNode -->|distribute chunks| TS_Data1[TimescaleDB Data Node 1]
        TS_AccessNode -->|distribute chunks| TS_Data2[TimescaleDB Data Node 2]
        TS_AccessNode -->|distribute chunks| TS_Data3[TimescaleDB Data Node 3]
    end
```

### 1. Vertical Scaling Limits
- Current system targets 128GB RAM, 32-core NVMe primary cluster.
- This will comfortably support up to **50 million ticks per day** (avg ~500-1000 ticks/sec).

### 2. Multi-Node TimescaleDB
- Once volume exceeds vertical constraints:
  1. Set up a multi-node TimescaleDB cluster with **1 Access Node** and **N Data Nodes**.
  2. The Access Node receives all inserts and distributes them to the Data Nodes based on a hash of the partition key (`symbol`).
  3. Continuous aggregates run locally in parallel across all data nodes.

### 3. Read/Write Splitting & Horizontal Sharding
- **User & Portfolio Sharding**: Relational data (`core` and `trading`) can be sharded using **Citus** or partitioned horizontally by `user_id` range.
- **Read replicas**: Increase asynchronous read replicas to scale query capacity for historical chart requests.

### 4. Redis Cluster Transition
- Switch from single-replica Redis sentinel setup to a **Redis Cluster** (3 shards, 3 replicas) to scale the pub/sub connection limits as concurrently active users grow.

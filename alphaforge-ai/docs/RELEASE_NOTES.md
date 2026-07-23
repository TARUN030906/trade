# AlphaForge AI Production Release Notes (v2.0.0)

This document contains the release notes, migration guide, upgrade procedures, launch checklists, and operational instructions for deploying the **AlphaForge AI Production Platform**.

---

## 1. Feature Highlights (Changelog)

AlphaForge AI v2.0.0 integrates the complete AI-trading, portfolio management, automated workflows, and DevOps suites:
- **Unified Gateway Routing `/api`**: Seamless proxying for identity authentication, portfolio balancing, option chains, news feeds, and execution signals.
- **Platform Performance & Telemetry**: Dynamic Python thread stack dumps, SQLAlchemy connection pool health meters, L1/L2 multi-level cache warmups, and garbage collection diagnostics.
- **AIOps & Self-Healing**: Incident alert aggregations, automated remediation scripts execution, and disaster backups restoration.
- **Command Center & Personalization**: Next.js workspaces grids rendering with real-time websocket delta streams.

---

## 2. Dependency Manifest
Specified system requirements:
- **Python**: `>=3.10`
- **Node.js**: `>=18`
- **PostgreSQL**: `15` (or higher)
- **Redis**: `7` (or higher)
- **Required Libraries**: `fastapi`, `sqlalchemy`, `redis.asyncio`, `psutil`, `cryptography`, `pytest`, `pytest-asyncio`.

---

## 3. Database Migration & Upgrade Guide

Follow these steps to upgrade existing databases:
1. **Take Backup**: Run backup script before applying migrations.
   ```bash
   curl -X POST http://localhost:8000/api/devops/backups
   ```
2. **Apply Alembic Migrations**:
   ```bash
   apps/api/venv/Scripts/alembic upgrade head
   ```
3. **Warm Up Caches**: Warm cache via API request or trigger scheduling:
   ```bash
   curl -X POST http://localhost:8000/api/performance/tune
   ```

---

## 4. Production Checklists

### Launch Checklist
- [ ] Confirm all environment parameters inside `.env.production` are populated.
- [ ] Validate Docker host has connection paths open to network brokers (e.g. Zerodha).
- [ ] Run automated E2E tests before public traffic allocation.

### Monitoring Checklist
- [ ] Verify Prometheus port `9090` is crawling gateway `/metrics`.
- [ ] Set up alerts for API Latency p95 exceeding $80\text{ms}$.
- [ ] Monitor Redis cache hit ratio. Alert if under $70\%$.

### Security Checklist
- [ ] Disable dev debugging mode (`ENV=production`).
- [ ] Rotate base encryption secrets (`JWT_SECRET`, `POSTGRES_PASSWORD`).
- [ ] Audit user privilege scopes to restrict critical operational endpoints to administrators.

### Backup & Recovery Checklist
- [ ] Schedule daily cron job execution for database backup dumps.
- [ ] Verify S3 archive uploads with automated verification checksum checks.
- [ ] Keep active blue/green standby replicas ready for instant failover switches.

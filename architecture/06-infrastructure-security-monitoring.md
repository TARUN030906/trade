# TradeMind AI — Infrastructure, Security, Monitoring & Scalability

---

## 1. Deployment Architecture

```mermaid
graph TB
    subgraph "Internet"
        Browser["Browser Client"]
    end

    subgraph "Edge"
        Nginx["Nginx (TLS + Rate Limit + Static)"]
    end

    subgraph "Application Tier (Docker Compose)"
        Frontend["Next.js (Node 20)"]
        Backend["FastAPI (Uvicorn x4 workers)"]
        Celery_W["Celery Workers x2"]
        Celery_B["Celery Beat (Scheduler)"]
    end

    subgraph "Data Tier"
        PG["PostgreSQL 16 + TimescaleDB"]
        Redis["Redis 7 (Cache + PubSub + Queue)"]
    end

    subgraph "ML Tier"
        MLflow_S["MLflow Server"]
        ModelStore["Model Artifact Store (filesystem)"]
    end

    subgraph "Observability"
        Prometheus["Prometheus"]
        Grafana["Grafana"]
        Loki["Loki (Log Aggregation)"]
    end

    Browser --> Nginx
    Nginx -->|"/api/*"| Backend
    Nginx -->|"/*"| Frontend
    Nginx -->|"/ws/*"| Backend
    Backend --> PG & Redis
    Backend --> MLflow_S
    Celery_W --> PG & Redis
    Celery_W --> MLflow_S & ModelStore
    Celery_B --> Redis
    Backend --> Prometheus
    Frontend --> Prometheus
    Prometheus --> Grafana
    Backend -->|"stdout JSON"| Loki
    Celery_W -->|"stdout JSON"| Loki
    Loki --> Grafana
```

### Docker Compose Services

| Service | Image | Ports | Replicas |
|---|---|---|---|
| `nginx` | nginx:1.25-alpine | 80, 443 | 1 |
| `frontend` | node:20-alpine (custom) | 3000 | 1 |
| `backend` | python:3.12-slim (custom) | 8000 | 1 (4 workers) |
| `celery-worker` | same as backend | — | 2 |
| `celery-beat` | same as backend | — | 1 |
| `postgres` | timescale/timescaledb:latest-pg16 | 5432 | 1 |
| `redis` | redis:7-alpine | 6379 | 1 |
| `mlflow` | python:3.12-slim (custom) | 5000 | 1 |
| `prometheus` | prom/prometheus:latest | 9090 | 1 |
| `grafana` | grafana/grafana:latest | 3001 | 1 |

---

## 2. Nginx Configuration Architecture

```
nginx.conf
├── upstream backend    → backend:8000
├── upstream frontend   → frontend:3000
├── upstream mlflow     → mlflow:5000
│
├── server :443 (TLS)
│   ├── /              → proxy_pass frontend
│   ├── /api/          → proxy_pass backend
│   ├── /ws/           → proxy_pass backend (WebSocket upgrade)
│   ├── /mlflow/       → proxy_pass mlflow (admin only)
│   └── rate_limit     → zone=api burst=20 nodelay
│
└── server :80 → redirect 443
```

---

## 3. Security Architecture

### 3.1 Authentication Flow

```mermaid
sequenceDiagram
    participant Client as Browser
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Cache as Redis

    Client->>API: POST /auth/login {email, password}
    API->>DB: lookup user by email
    DB-->>API: user record
    API->>API: bcrypt.verify(password, hash)
    API->>API: generate JWT (access=15m, refresh=7d)
    API->>Cache: store refresh_token → user_id
    API-->>Client: { access_token, refresh_token }

    Note over Client,API: Subsequent requests
    Client->>API: GET /api/... Authorization: Bearer <access_token>
    API->>API: decode + verify JWT
    API-->>Client: 200 response

    Note over Client,API: Token refresh
    Client->>API: POST /auth/refresh { refresh_token }
    API->>Cache: validate refresh_token
    API->>API: generate new access_token
    API-->>Client: { access_token }
```

### 3.2 Security Layers

| Layer | Implementation |
|---|---|
| **Transport** | TLS 1.3 via Nginx, HSTS headers |
| **Authentication** | JWT RS256, access (15m) + refresh (7d) tokens |
| **Password** | bcrypt (12 rounds) |
| **Authorization** | RBAC: Admin, Trader, Viewer roles |
| **CORS** | Whitelist frontend origin only |
| **CSP** | Content-Security-Policy headers |
| **Rate Limiting** | Nginx zone + Redis sliding window (per user + per IP) |
| **Input Validation** | Pydantic v2 strict schemas at every endpoint |
| **SQL Injection** | SQLAlchemy parameterized queries (no raw SQL) |
| **XSS** | React auto-escaping + CSP |
| **CSRF** | SameSite cookies + double-submit token |
| **Secrets** | Environment variables via `.env`, never in code |
| **API Keys** | SHA-256 hashed storage, scoped permissions |
| **Dependency Audit** | GitHub Dependabot + `pip-audit` in CI |

---

## 4. Logging Architecture

### 4.1 Structured Logging Pipeline

```mermaid
graph LR
    App["FastAPI / Celery"] -->|"structlog JSON"| Stdout["stdout"]
    Stdout --> Docker["Docker Log Driver"]
    Docker --> Loki["Grafana Loki"]
    Loki --> Grafana["Grafana Explore"]
```

### 4.2 Log Schema

```json
{
  "timestamp": "2024-01-15T14:30:00.123Z",
  "level": "info",
  "logger": "trademind.trading.engine",
  "message": "Order filled",
  "request_id": "a1b2c3d4-uuid",
  "user_id": "user-uuid",
  "context": {
    "order_id": "ord-uuid",
    "symbol": "AAPL",
    "side": "BUY",
    "quantity": 100,
    "fill_price": 175.42,
    "latency_ms": 12
  }
}
```

### 4.3 Log Levels by Environment

| Level | Development | Staging | Production |
|---|---|---|---|
| DEBUG | ✅ | ✅ | ❌ |
| INFO | ✅ | ✅ | ✅ |
| WARNING | ✅ | ✅ | ✅ |
| ERROR | ✅ | ✅ | ✅ + Alert |
| CRITICAL | ✅ | ✅ | ✅ + PagerDuty |

---

## 5. Monitoring Architecture

### 5.1 Metrics Collection

```mermaid
graph LR
    subgraph "Sources"
        BE["FastAPI (prometheus-fastapi)"]
        Celery_M["Celery (flower metrics)"]
        PG_M["PostgreSQL (pg_exporter)"]
        Redis_M["Redis (redis_exporter)"]
        Node["Node Exporter (host)"]
    end

    Prometheus["Prometheus"] --> Grafana["Grafana Dashboards"]
    BE & Celery_M & PG_M & Redis_M & Node --> Prometheus
    Grafana --> Alerts["Alert Manager → Slack / Email"]
```

### 5.2 Key Dashboards

| Dashboard | Panels |
|---|---|
| **System Overview** | CPU, memory, disk, network per container |
| **API Performance** | Request rate, latency percentiles (p50/p95/p99), error rate |
| **WebSocket** | Active connections, messages/sec, subscription count |
| **Trading Engine** | Orders/min, fill latency, position count, virtual P&L |
| **AI Pipeline** | Inference latency, signal rate, model drift scores |
| **Database** | Query latency, connection pool, table sizes, replication lag |
| **Redis** | Hit rate, memory usage, pub/sub throughput |
| **Celery** | Task queue depth, execution time, failure rate |

### 5.3 Alert Rules

| Alert | Condition | Severity |
|---|---|---|
| High API Latency | p99 > 2s for 5min | Warning |
| API Error Rate | 5xx > 5% for 3min | Critical |
| WebSocket Disconnects | > 50 in 1min | Warning |
| Database Connection Pool | > 80% utilized | Warning |
| Redis Memory | > 80% of max | Warning |
| Celery Queue Depth | > 100 pending for 5min | Warning |
| Model Inference Slow | > 500ms average | Warning |
| Model Drift Detected | PSI > 0.2 | Critical |
| Disk Space | < 10% free | Critical |

---

## 6. CI/CD Pipeline (GitHub Actions)

```mermaid
graph LR
    subgraph "On Push / PR"
        Lint["Lint (ruff, eslint)"]
        Types["Type Check (mypy, tsc)"]
        UnitTest["Unit Tests"]
        IntTest["Integration Tests"]
        Security["Security Scan (bandit, npm audit)"]
    end

    subgraph "On Merge to Main"
        Build["Docker Build"]
        Push["Push to Registry"]
        Deploy_S["Deploy to Staging"]
        Smoke["Smoke Tests"]
    end

    subgraph "Manual / Scheduled"
        Deploy_P["Deploy to Production"]
        Migrate["Run Migrations"]
    end

    Lint & Types --> UnitTest --> IntTest --> Security
    Security --> Build --> Push --> Deploy_S --> Smoke
    Smoke -->|"approve"| Deploy_P --> Migrate
```

---

## 7. Scalability Strategy

### 7.1 Horizontal Scaling Path

```mermaid
graph TB
    subgraph "V1 — Single Node (Current)"
        SN["Docker Compose on Ubuntu VPS"]
    end

    subgraph "V2 — Multi-Worker"
        MW["Multiple Uvicorn workers + Celery workers"]
    end

    subgraph "V3 — Multi-Node"
        LB2["HAProxy/Nginx LB"]
        N1["App Node 1"]
        N2["App Node 2"]
        PGR["PostgreSQL with read replicas"]
        RedisC["Redis Cluster"]
    end

    subgraph "V4 — Kubernetes (Future)"
        K8s["Kubernetes Cluster"]
        HPA["Horizontal Pod Autoscaler"]
        TSD["TimescaleDB Managed"]
    end

    SN --> MW --> LB2
    LB2 --> N1 & N2
    N1 & N2 --> PGR & RedisC
    LB2 --> K8s
    K8s --> HPA & TSD
```

### 7.2 Scaling Decisions

| Component | V1 Strategy | Future Strategy |
|---|---|---|
| **API Server** | 4 Uvicorn workers (1 container) | Kubernetes HPA based on CPU/RPS |
| **WebSocket** | In-process connection manager | Separate WS pods + Redis for state |
| **Celery Workers** | 2 workers (1 container) | Auto-scaled worker pods |
| **PostgreSQL** | Single instance | Primary + read replicas |
| **TimescaleDB** | Same PostgreSQL instance | Dedicated TimescaleDB managed service |
| **Redis** | Single instance | Redis Cluster (3 nodes) |
| **ML Inference** | In-process (Celery worker) | Dedicated GPU pods with model serving |
| **Frontend** | Single Next.js instance | CDN + edge caching |

### 7.3 Performance Targets

| Metric | Target |
|---|---|
| API response (p95) | < 200ms |
| WebSocket message latency | < 50ms |
| Chart data load | < 500ms for 1 year daily |
| AI signal generation | < 2s end-to-end |
| Backtest (1 year, 1 strategy) | < 30s |
| Dashboard page load | < 2s (LCP) |
| Concurrent WebSocket connections | 500+ (V1) |
| Database queries | < 100ms (p95) |

---

## 8. Module Dependency Diagram

```mermaid
graph TB
    subgraph "Shared Kernel"
        Core["core (security, events, logging, middleware)"]
        Shared["shared (types, protocols, utils)"]
    end

    subgraph "Domain Modules"
        Auth["auth"]
        Market["market"]
        Trading["trading"]
        AI["ai"]
        Portfolio["portfolio"]
        Backtest["backtest"]
        News["news"]
    end

    Auth --> Core & Shared
    Market --> Core & Shared
    Trading --> Core & Shared & Market
    AI --> Core & Shared & Market & News
    Portfolio --> Core & Shared & Trading
    Backtest --> Core & Shared & Market & Trading & AI
    News --> Core & Shared

    style Core fill:#a855f7,color:#fff
    style Shared fill:#a855f7,color:#fff
```

**Dependency rules:**
- Domain modules depend ONLY on `core` + `shared` + explicitly declared sibling modules
- No circular dependencies — enforced by import linting
- Modules communicate via **Event Bus** not direct imports (except for query reads)
- `core` and `shared` never depend on any domain module

---

## 9. Environment Configuration

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `JWT_SECRET_KEY` | JWT signing key (RS256 private key) | — |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL | `15` |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL | `7` |
| `CORS_ORIGINS` | Allowed frontend origins | `["http://localhost:3000"]` |
| `MLFLOW_TRACKING_URI` | MLflow server URI | `http://mlflow:5000` |
| `CELERY_BROKER_URL` | Celery broker (Redis) | `redis://localhost:6379/1` |
| `MARKET_DATA_PROVIDER` | Data provider (`yahoo`, `alpha_vantage`) | `yahoo` |
| `PAPER_TRADING_INITIAL_CAPITAL` | Default virtual capital | `100000` |
| `LOG_LEVEL` | Minimum log level | `INFO` |
| `ENVIRONMENT` | `development`, `staging`, `production` | `development` |

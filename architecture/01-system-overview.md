# TradeMind AI — System Architecture Overview

> **Version**: 1.0 | **Type**: Paper Trading Only | **Target**: Desktop-First Web Application

---

## 1. System Vision

TradeMind AI is an institutional-grade AI-powered quantitative research and paper trading platform. It combines real-time market intelligence, professional charting, autonomous AI analysis, and paper trading simulation into a unified desktop-first web experience.

### Core Capabilities (V1)

| Capability | Description |
|---|---|
| **Live Market Monitoring** | Real-time price feeds via WebSocket with sub-second latency |
| **Professional Charting** | TradingView Lightweight Charts with 50+ technical indicators |
| **AI Market Analysis** | Multi-model ensemble (PyTorch, LightGBM, XGBoost, CatBoost) |
| **Pattern Recognition** | CNN-based candlestick/chart pattern detection |
| **News Intelligence** | NLP-powered sentiment analysis with Transformers |
| **Paper Trading** | Virtual portfolio execution engine with configurable capital |
| **Backtesting** | Historical strategy simulation with tick-level accuracy |
| **Portfolio Analytics** | Risk metrics, P&L attribution, Sharpe/Sortino ratios |
| **Continuous Learning** | Online model retraining with MLflow experiment tracking |

---

## 2. High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend — Next.js 15"
        UI["React UI + Shadcn"]
        Charts["TradingView Charts"]
        WS_Client["WebSocket Client"]
        State["Zustand State"]
    end

    subgraph "API Gateway — Nginx"
        LB["Load Balancer"]
        SSL["TLS Termination"]
        RL["Rate Limiter"]
    end

    subgraph "Backend — FastAPI"
        REST["REST API Layer"]
        WS_Server["WebSocket Server"]
        EventBus["Event Bus"]
    end

    subgraph "Domain Services"
        Market["Market Data Service"]
        Trading["Paper Trading Engine"]
        AI_Svc["AI Analysis Service"]
        Portfolio["Portfolio Service"]
        News["News Intelligence"]
        Backtest["Backtesting Engine"]
    end

    subgraph "AI Engine"
        Ensemble["Model Ensemble"]
        Features["Feature Engineering"]
        MLOps["MLflow Registry"]
    end

    subgraph "Data Layer"
        PG["PostgreSQL"]
        TS["TimescaleDB"]
        RD["Redis"]
    end

    subgraph "Infrastructure"
        Docker["Docker Compose"]
        Monitor["Prometheus + Grafana"]
        Logs["Structured Logging"]
    end

    UI --> LB --> REST
    WS_Client --> LB --> WS_Server
    REST --> EventBus
    WS_Server --> EventBus
    EventBus --> Market & Trading & AI_Svc & Portfolio & News & Backtest
    Market --> Features --> Ensemble
    Ensemble --> MLOps
    Market --> TS
    Trading --> PG
    Portfolio --> PG
    AI_Svc --> RD
    EventBus --> RD
```

---

## 3. Design Principles

| Principle | Application |
|---|---|
| **Clean Architecture** | Concentric layers: Domain → Application → Infrastructure → Presentation |
| **Domain-Driven Design** | Bounded contexts: Market, Trading, AI, Portfolio, News |
| **SOLID** | Single-responsibility services, interface-based abstractions |
| **Repository Pattern** | Data access abstracted behind interfaces per aggregate |
| **Dependency Injection** | FastAPI `Depends()` + Python protocols for all services |
| **Event-Driven** | Redis Pub/Sub internal event bus for inter-module communication |
| **Feature-Based Modules** | Each module is self-contained with own routes, services, repos |

---

## 4. Bounded Contexts

```mermaid
graph LR
    subgraph "Market Context"
        MD["Market Data"]
        TI["Technical Indicators"]
        PR["Pattern Recognition"]
    end

    subgraph "Trading Context"
        OE["Order Engine"]
        PM["Position Manager"]
        RM["Risk Manager"]
    end

    subgraph "AI Context"
        FE["Feature Engineering"]
        ME["Model Ensemble"]
        ML["MLflow Ops"]
    end

    subgraph "Portfolio Context"
        PA["Portfolio Analytics"]
        PF["Performance Metrics"]
        RR["Risk Reports"]
    end

    subgraph "News Context"
        NF["News Feed"]
        SA["Sentiment Analysis"]
        ES["Event Signals"]
    end

    MD -->|"price_updated"| FE
    MD -->|"price_updated"| OE
    ME -->|"signal_generated"| OE
    OE -->|"order_filled"| PM
    PM -->|"position_changed"| PA
    SA -->|"sentiment_scored"| ME
    ES -->|"event_detected"| RM
```

---

## 5. Technology Matrix

### Frontend

| Technology | Purpose |
|---|---|
| Next.js 15 (App Router) | Server/client rendering, routing, API proxy |
| React 19 | Component architecture |
| TypeScript 5 | Type safety |
| Tailwind CSS 4 | Utility-first styling |
| Shadcn/UI | Headless component library |
| TradingView Lightweight Charts | Professional candlestick/line charts |
| Framer Motion | Animations and transitions |
| Zustand | Client state management |
| TanStack Query | Server state / data fetching |
| Socket.io Client | Real-time WebSocket communication |

### Backend

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core language |
| FastAPI 0.115+ | REST + WebSocket framework |
| AsyncIO | Async event loop |
| Uvicorn + Gunicorn | ASGI server |
| SQLAlchemy 2.0 (async) | ORM with async session |
| Alembic | Database migrations |
| Pydantic v2 | Schema validation |
| Redis 7 | Cache, event bus, rate limiting |
| Celery | Background task queue |

### AI/ML

| Technology | Purpose |
|---|---|
| PyTorch 2.x | Deep learning (LSTM, Transformer, CNN) |
| LightGBM | Gradient boosting (tabular features) |
| XGBoost | Gradient boosting (ensemble member) |
| CatBoost | Gradient boosting (categorical features) |
| Transformers (HuggingFace) | NLP sentiment models |
| MLflow | Experiment tracking, model registry |
| scikit-learn | Feature preprocessing, evaluation |
| TA-Lib / pandas-ta | Technical indicator computation |

### Data

| Technology | Purpose |
|---|---|
| PostgreSQL 16 | Relational data (users, orders, portfolios) |
| TimescaleDB | Time-series OHLCV data, tick data |
| Redis | Session cache, real-time state, pub/sub |

### Infrastructure

| Technology | Purpose |
|---|---|
| Docker + Compose | Containerization |
| Nginx | Reverse proxy, TLS, rate limiting |
| GitHub Actions | CI/CD pipelines |
| Prometheus | Metrics collection |
| Grafana | Dashboards and alerting |
| Ubuntu 22.04 LTS | Host OS |

---

## 6. Communication Patterns

| Pattern | Implementation | Use Case |
|---|---|---|
| **REST API** | FastAPI routes | CRUD operations, queries |
| **WebSocket** | FastAPI WebSocket + Socket.io | Real-time prices, signals, notifications |
| **Event Bus** | Redis Pub/Sub | Inter-service async events |
| **Task Queue** | Celery + Redis | ML training, backtesting, report generation |
| **Server-Sent Events** | FastAPI StreamingResponse | Long-running operation progress |

---

## 7. Cross-Cutting Concerns

| Concern | Implementation |
|---|---|
| **Authentication** | JWT (access + refresh tokens), bcrypt password hashing |
| **Authorization** | Role-based (Admin, Trader, Viewer) + resource-level ownership |
| **Rate Limiting** | Nginx + Redis sliding window |
| **Logging** | structlog → JSON → stdout → Loki/ELK |
| **Correlation** | UUID request IDs propagated through all layers |
| **Validation** | Pydantic v2 schemas at API boundary |
| **Error Handling** | Global exception handlers with structured error responses |
| **Health Checks** | `/health`, `/ready` endpoints per service |

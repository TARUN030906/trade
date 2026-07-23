# TradeMind AI — Folder Structure & Frontend Architecture

---

## 1. Project Folder Structure

```
trademind-ai/
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
├── .github/
│   └── workflows/
│       ├── ci-frontend.yml
│       ├── ci-backend.yml
│       ├── deploy-staging.yml
│       └── deploy-production.yml
│
├── frontend/                          # Next.js 15 Application
│   ├── package.json
│   ├── next.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── postcss.config.js
│   ├── .env.local
│   ├── public/
│   │   ├── fonts/
│   │   └── icons/
│   ├── src/
│   │   ├── app/                       # App Router pages
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx               # Dashboard (landing)
│   │   │   ├── (auth)/
│   │   │   │   ├── login/page.tsx
│   │   │   │   └── register/page.tsx
│   │   │   ├── dashboard/
│   │   │   │   └── page.tsx
│   │   │   ├── charts/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [symbol]/page.tsx
│   │   │   ├── trading/
│   │   │   │   ├── page.tsx           # Paper trading console
│   │   │   │   └── orders/page.tsx
│   │   │   ├── ai/
│   │   │   │   ├── page.tsx           # AI analysis dashboard
│   │   │   │   ├── signals/page.tsx
│   │   │   │   └── models/page.tsx
│   │   │   ├── backtest/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/page.tsx
│   │   │   ├── portfolio/
│   │   │   │   ├── page.tsx
│   │   │   │   └── analytics/page.tsx
│   │   │   ├── news/
│   │   │   │   └── page.tsx
│   │   │   ├── screener/
│   │   │   │   └── page.tsx
│   │   │   ├── watchlist/
│   │   │   │   └── page.tsx
│   │   │   └── settings/
│   │   │       └── page.tsx
│   │   │
│   │   ├── components/
│   │   │   ├── ui/                    # Shadcn/UI primitives
│   │   │   ├── layout/
│   │   │   │   ├── AppShell.tsx
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   ├── TopBar.tsx
│   │   │   │   └── CommandPalette.tsx
│   │   │   ├── charts/
│   │   │   │   ├── CandlestickChart.tsx
│   │   │   │   ├── IndicatorOverlay.tsx
│   │   │   │   ├── VolumeChart.tsx
│   │   │   │   ├── DrawingTools.tsx
│   │   │   │   └── ChartToolbar.tsx
│   │   │   ├── trading/
│   │   │   │   ├── OrderForm.tsx
│   │   │   │   ├── OrderBook.tsx
│   │   │   │   ├── PositionTable.tsx
│   │   │   │   └── TradeHistory.tsx
│   │   │   ├── ai/
│   │   │   │   ├── SignalCard.tsx
│   │   │   │   ├── ModelPerformance.tsx
│   │   │   │   ├── PredictionChart.tsx
│   │   │   │   └── SentimentGauge.tsx
│   │   │   ├── portfolio/
│   │   │   │   ├── PortfolioSummary.tsx
│   │   │   │   ├── AllocationChart.tsx
│   │   │   │   ├── PnLChart.tsx
│   │   │   │   └── RiskMetrics.tsx
│   │   │   ├── news/
│   │   │   │   ├── NewsFeed.tsx
│   │   │   │   ├── NewsCard.tsx
│   │   │   │   └── SentimentBadge.tsx
│   │   │   └── shared/
│   │   │       ├── DataTable.tsx
│   │   │       ├── Ticker.tsx
│   │   │       ├── PriceDisplay.tsx
│   │   │       ├── LoadingSpinner.tsx
│   │   │       └── ErrorBoundary.tsx
│   │   │
│   │   ├── features/                  # Feature-based logic modules
│   │   │   ├── market/
│   │   │   │   ├── hooks/
│   │   │   │   │   ├── useMarketData.ts
│   │   │   │   │   ├── useWebSocket.ts
│   │   │   │   │   └── useIndicators.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── marketApi.ts
│   │   │   │   ├── types/
│   │   │   │   │   └── market.types.ts
│   │   │   │   └── utils/
│   │   │   │       └── formatters.ts
│   │   │   ├── trading/
│   │   │   │   ├── hooks/
│   │   │   │   │   ├── usePaperTrading.ts
│   │   │   │   │   ├── useOrders.ts
│   │   │   │   │   └── usePositions.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── tradingApi.ts
│   │   │   │   └── types/
│   │   │   │       └── trading.types.ts
│   │   │   ├── ai/
│   │   │   │   ├── hooks/
│   │   │   │   │   ├── useSignals.ts
│   │   │   │   │   ├── useModels.ts
│   │   │   │   │   └── usePredictions.ts
│   │   │   │   ├── api/
│   │   │   │   │   └── aiApi.ts
│   │   │   │   └── types/
│   │   │   │       └── ai.types.ts
│   │   │   ├── portfolio/
│   │   │   │   ├── hooks/
│   │   │   │   ├── api/
│   │   │   │   └── types/
│   │   │   ├── backtest/
│   │   │   │   ├── hooks/
│   │   │   │   ├── api/
│   │   │   │   └── types/
│   │   │   └── news/
│   │   │       ├── hooks/
│   │   │       ├── api/
│   │   │       └── types/
│   │   │
│   │   ├── stores/                    # Zustand stores
│   │   │   ├── marketStore.ts
│   │   │   ├── tradingStore.ts
│   │   │   ├── portfolioStore.ts
│   │   │   ├── aiStore.ts
│   │   │   ├── uiStore.ts
│   │   │   └── authStore.ts
│   │   │
│   │   ├── lib/
│   │   │   ├── api-client.ts          # Axios/fetch wrapper
│   │   │   ├── ws-client.ts           # WebSocket manager
│   │   │   ├── chart-utils.ts
│   │   │   ├── auth.ts
│   │   │   └── utils.ts
│   │   │
│   │   ├── config/
│   │   │   ├── constants.ts
│   │   │   ├── routes.ts
│   │   │   └── indicators.ts
│   │   │
│   │   └── styles/
│   │       └── globals.css
│   │
│   └── Dockerfile
│
├── backend/                           # FastAPI Application
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/
│   ├── src/
│   │   ├── main.py                    # FastAPI app factory
│   │   ├── config/
│   │   │   ├── settings.py            # Pydantic BaseSettings
│   │   │   ├── database.py            # Async engine + session
│   │   │   └── redis.py               # Redis connection pool
│   │   │
│   │   ├── core/                      # Cross-cutting
│   │   │   ├── security/
│   │   │   │   ├── jwt.py
│   │   │   │   ├── hashing.py
│   │   │   │   └── permissions.py
│   │   │   ├── middleware/
│   │   │   │   ├── correlation.py
│   │   │   │   ├── rate_limit.py
│   │   │   │   └── timing.py
│   │   │   ├── events/
│   │   │   │   ├── event_bus.py       # Redis Pub/Sub abstraction
│   │   │   │   ├── event_types.py
│   │   │   │   └── handlers.py
│   │   │   ├── exceptions/
│   │   │   │   ├── base.py
│   │   │   │   └── handlers.py
│   │   │   └── logging/
│   │   │       ├── config.py
│   │   │       └── structured.py
│   │   │
│   │   ├── modules/                   # Feature modules (DDD)
│   │   │   ├── auth/
│   │   │   │   ├── domain/
│   │   │   │   │   ├── entities.py
│   │   │   │   │   └── value_objects.py
│   │   │   │   ├── application/
│   │   │   │   │   ├── schemas.py
│   │   │   │   │   └── services.py
│   │   │   │   ├── infrastructure/
│   │   │   │   │   └── repository.py
│   │   │   │   └── presentation/
│   │   │   │       └── routes.py
│   │   │   │
│   │   │   ├── market/
│   │   │   │   ├── domain/
│   │   │   │   │   ├── entities.py     # OHLCV, Ticker, Indicator
│   │   │   │   │   ├── value_objects.py
│   │   │   │   │   └── events.py
│   │   │   │   ├── application/
│   │   │   │   │   ├── schemas.py
│   │   │   │   │   ├── services.py
│   │   │   │   │   └── indicators.py
│   │   │   │   ├── infrastructure/
│   │   │   │   │   ├── repository.py
│   │   │   │   │   ├── data_providers/
│   │   │   │   │   │   ├── base.py    # Abstract provider
│   │   │   │   │   │   ├── yahoo.py
│   │   │   │   │   │   └── alpha_vantage.py
│   │   │   │   │   └── ws_feeds.py
│   │   │   │   └── presentation/
│   │   │   │       ├── routes.py
│   │   │   │       └── websockets.py
│   │   │   │
│   │   │   ├── trading/
│   │   │   │   ├── domain/
│   │   │   │   │   ├── entities.py     # Order, Position, Trade
│   │   │   │   │   ├── value_objects.py
│   │   │   │   │   ├── events.py
│   │   │   │   │   └── rules.py        # Trading rules engine
│   │   │   │   ├── application/
│   │   │   │   │   ├── schemas.py
│   │   │   │   │   ├── services.py
│   │   │   │   │   └── paper_engine.py # Paper trading execution
│   │   │   │   ├── infrastructure/
│   │   │   │   │   ├── repository.py
│   │   │   │   │   └── broker_adapters/
│   │   │   │   │       ├── base.py     # Abstract broker
│   │   │   │   │       └── paper.py    # Paper broker adapter
│   │   │   │   └── presentation/
│   │   │   │       ├── routes.py
│   │   │   │       └── websockets.py
│   │   │   │
│   │   │   ├── ai/
│   │   │   │   ├── domain/
│   │   │   │   │   ├── entities.py     # Signal, Prediction, Model
│   │   │   │   │   └── events.py
│   │   │   │   ├── application/
│   │   │   │   │   ├── schemas.py
│   │   │   │   │   ├── services.py
│   │   │   │   │   └── pipeline.py     # ML pipeline orchestator
│   │   │   │   ├── infrastructure/
│   │   │   │   │   ├── repository.py
│   │   │   │   │   ├── models/
│   │   │   │   │   │   ├── lstm.py
│   │   │   │   │   │   ├── transformer.py
│   │   │   │   │   │   ├── cnn_pattern.py
│   │   │   │   │   │   ├── lgbm.py
│   │   │   │   │   │   ├── xgb.py
│   │   │   │   │   │   └── catboost_model.py
│   │   │   │   │   ├── feature_store.py
│   │   │   │   │   └── mlflow_client.py
│   │   │   │   └── presentation/
│   │   │   │       └── routes.py
│   │   │   │
│   │   │   ├── portfolio/
│   │   │   │   ├── domain/
│   │   │   │   ├── application/
│   │   │   │   ├── infrastructure/
│   │   │   │   └── presentation/
│   │   │   │
│   │   │   ├── backtest/
│   │   │   │   ├── domain/
│   │   │   │   ├── application/
│   │   │   │   ├── infrastructure/
│   │   │   │   └── presentation/
│   │   │   │
│   │   │   └── news/
│   │   │       ├── domain/
│   │   │       ├── application/
│   │   │       ├── infrastructure/
│   │   │       └── presentation/
│   │   │
│   │   └── shared/                    # Shared kernel
│   │       ├── types.py
│   │       ├── protocols.py           # Python Protocol interfaces
│   │       └── utils.py
│   │
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   │
│   └── Dockerfile
│
├── infrastructure/
│   ├── nginx/
│   │   ├── nginx.conf
│   │   └── ssl/
│   ├── postgres/
│   │   └── init.sql
│   ├── redis/
│   │   └── redis.conf
│   ├── prometheus/
│   │   └── prometheus.yml
│   ├── grafana/
│   │   └── dashboards/
│   └── scripts/
│       ├── setup.sh
│       └── seed-data.sh
│
└── docs/
    └── architecture/
```

---

## 2. Frontend Architecture

### 2.1 Layer Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        Pages["App Router Pages"]
        Components["React Components"]
        Layouts["Layout Components"]
    end

    subgraph "Feature Layer"
        Hooks["Custom Hooks"]
        API["API Functions"]
        Types["TypeScript Types"]
    end

    subgraph "State Layer"
        Zustand["Zustand Stores"]
        TanStack["TanStack Query Cache"]
    end

    subgraph "Infrastructure Layer"
        APIClient["API Client (fetch)"]
        WSClient["WebSocket Manager"]
        ChartLib["TradingView Charts"]
    end

    Pages --> Components
    Components --> Hooks
    Hooks --> Zustand & TanStack
    Hooks --> API
    API --> APIClient
    Zustand --> WSClient
    Components --> ChartLib
```

### 2.2 State Management Strategy

| Store | Type | Contents |
|---|---|---|
| `marketStore` | Zustand | Live prices, order book, active symbol |
| `tradingStore` | Zustand | Open orders, positions, virtual balance |
| `portfolioStore` | Zustand | Holdings, P&L snapshots |
| `aiStore` | Zustand | Active signals, model status |
| `uiStore` | Zustand | Sidebar state, theme, layout preferences |
| `authStore` | Zustand | User session, tokens, permissions |

**Server state** (historical data, backtest results, news) is managed by **TanStack Query** with configurable stale times.

### 2.3 WebSocket Client Architecture

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Hook as useWebSocket Hook
    participant WS as WebSocket Manager
    participant Store as Zustand Store
    participant Server as FastAPI WS

    UI->>Hook: subscribe("AAPL")
    Hook->>WS: connect + subscribe
    WS->>Server: ws://api/ws/market
    Server-->>WS: price_update stream
    WS->>Store: updatePrice("AAPL", data)
    Store-->>UI: re-render with new price
    UI->>Hook: unsubscribe("AAPL")
    Hook->>WS: unsubscribe
```

### 2.4 Charting Architecture

The charting system wraps TradingView Lightweight Charts:

```
CandlestickChart (wrapper)
├── useChartInstance()        — creates/destroys chart
├── useSeriesData()           — manages OHLCV series
├── useIndicatorOverlays()    — adds SMA, EMA, MACD, RSI etc.
├── useDrawingTools()         — trendlines, fibs, rectangles
├── useChartSync()            — syncs crosshair across panels
└── ChartToolbar              — timeframe selector, indicator picker
```

### 2.5 Responsive Layout Architecture

Desktop-first layout using a persistent sidebar + panel-based workspace:

```
┌─────────────────────────────────────────────────┐
│  TopBar (Ticker, Search, Notifications, User)   │
├──────┬──────────────────────────────────────────┤
│      │                                          │
│  S   │  Main Content Area                       │
│  i   │  ┌────────────────────────────────────┐  │
│  d   │  │  Chart Panel (resizable)           │  │
│  e   │  │                                    │  │
│  b   │  ├────────────────────────────────────┤  │
│  a   │  │  Bottom Panel (Orders/Positions)   │  │
│  r   │  │                                    │  │
│      │  └────────────────────────────────────┘  │
│      │                                          │
├──────┴──────────────────────────────────────────┤
│  Status Bar (Connection, Latency, Account)      │
└─────────────────────────────────────────────────┘
```

### 2.6 Key Design Patterns

| Pattern | Usage |
|---|---|
| **Compound Components** | Chart + Toolbar + Indicators as composable units |
| **Render Props** | Data tables with custom cell renderers |
| **Custom Hooks** | All data fetching/WS logic in hooks, not components |
| **Error Boundaries** | Per-panel isolation — one panel crash doesn't kill the app |
| **Suspense** | Loading states for async data with skeleton UIs |
| **Code Splitting** | Route-based + heavy component lazy loading (charts, AI views) |

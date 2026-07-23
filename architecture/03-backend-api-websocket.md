# TradeMind AI — Backend, API & WebSocket Architecture

---

## 1. Backend Layer Architecture (Clean Architecture)

```mermaid
graph TB
    subgraph "Presentation Layer"
        Routes["FastAPI Routes"]
        WS["WebSocket Endpoints"]
        Middleware["Middleware Stack"]
    end

    subgraph "Application Layer"
        Services["Application Services"]
        Schemas["Pydantic Schemas"]
        Pipeline["ML Pipeline"]
        UseCases["Use Cases / Commands"]
    end

    subgraph "Domain Layer"
        Entities["Domain Entities"]
        VO["Value Objects"]
        DomainEvents["Domain Events"]
        Rules["Business Rules"]
        Protocols["Repository Protocols"]
    end

    subgraph "Infrastructure Layer"
        RepoImpl["Repository Implementations"]
        DB["SQLAlchemy + TimescaleDB"]
        Cache["Redis Client"]
        ExtAPIs["External API Clients"]
        MLModels["ML Model Inference"]
    end

    Routes --> Services
    WS --> Services
    Services --> Entities & Protocols & UseCases
    UseCases --> Entities & Rules
    Protocols -.->|"implemented by"| RepoImpl
    RepoImpl --> DB & Cache & ExtAPIs
    Pipeline --> MLModels
```

### Module Structure (per DDD bounded context)

Each module under `src/modules/` follows this pattern:

```
modules/{context}/
├── domain/
│   ├── entities.py         # Core domain models (no ORM dependency)
│   ├── value_objects.py    # Immutable typed values (Price, Quantity, Symbol)
│   ├── events.py           # Domain events (OrderFilled, PriceUpdated)
│   └── rules.py            # Business invariants
├── application/
│   ├── schemas.py          # Pydantic request/response DTOs
│   ├── services.py         # Orchestrates domain logic
│   └── commands.py         # Command objects for use cases
├── infrastructure/
│   ├── repository.py       # SQLAlchemy implementation of domain protocols
│   ├── cache.py            # Redis caching layer
│   └── adapters/           # External service adapters
└── presentation/
    ├── routes.py            # FastAPI router
    ├── websockets.py        # WebSocket handlers
    └── dependencies.py      # Dependency injection providers
```

---

## 2. API Architecture

### 2.1 REST API Routes

```
/api/v1/
├── /auth
│   ├── POST   /register
│   ├── POST   /login
│   ├── POST   /refresh
│   └── POST   /logout
│
├── /market
│   ├── GET    /symbols                     # List available symbols
│   ├── GET    /symbols/{symbol}/quote      # Latest quote
│   ├── GET    /symbols/{symbol}/ohlcv      # Historical OHLCV data
│   ├── GET    /symbols/{symbol}/indicators # Computed indicators
│   └── GET    /screener                    # Stock screener with filters
│
├── /trading
│   ├── POST   /orders                      # Place paper order
│   ├── GET    /orders                      # List orders
│   ├── GET    /orders/{id}                 # Order detail
│   ├── DELETE /orders/{id}                 # Cancel paper order
│   ├── GET    /positions                   # Open positions
│   ├── POST   /positions/{id}/close       # Close position
│   └── GET    /trades                      # Trade history
│
├── /portfolio
│   ├── GET    /summary                     # Virtual portfolio summary
│   ├── GET    /performance                 # Returns and metrics
│   ├── GET    /allocation                  # Asset allocation
│   └── GET    /risk                        # Risk metrics (VaR, Sharpe)
│
├── /ai
│   ├── GET    /signals                     # Latest AI signals
│   ├── GET    /signals/{symbol}            # Signal for symbol
│   ├── GET    /predictions/{symbol}        # Price predictions
│   ├── GET    /patterns/{symbol}           # Detected chart patterns
│   ├── GET    /sentiment/{symbol}          # News sentiment score
│   ├── GET    /models                      # Model registry status
│   └── POST   /models/{id}/retrain        # Trigger model retrain
│
├── /backtest
│   ├── POST   /run                         # Launch backtest
│   ├── GET    /results                     # List backtests
│   ├── GET    /results/{id}                # Backtest detail
│   └── DELETE /results/{id}                # Delete backtest
│
├── /news
│   ├── GET    /feed                        # Latest news articles
│   ├── GET    /feed/{symbol}               # Symbol-specific news
│   └── GET    /sentiment/market            # Aggregate market sentiment
│
├── /watchlist
│   ├── GET    /                            # Get user watchlists
│   ├── POST   /                            # Create watchlist
│   ├── PUT    /{id}                        # Update watchlist
│   └── DELETE /{id}                        # Delete watchlist
│
└── /system
    ├── GET    /health                      # Health check
    ├── GET    /ready                       # Readiness probe
    └── GET    /metrics                     # Prometheus metrics
```

### 2.2 API Design Standards

| Standard | Implementation |
|---|---|
| **Versioning** | URL path `/api/v1/` |
| **Pagination** | Cursor-based: `?cursor=xxx&limit=50` |
| **Filtering** | Query params: `?symbol=AAPL&from=2024-01-01` |
| **Sorting** | `?sort_by=created_at&order=desc` |
| **Error format** | `{ "error": { "code": "VALIDATION_ERROR", "message": "...", "details": [...] } }` |
| **Response envelope** | `{ "data": {...}, "meta": { "cursor": "...", "total": 100 } }` |
| **Rate limiting** | 100 req/min authenticated, 20 req/min anonymous |
| **Content-Type** | `application/json` |
| **Auth** | `Authorization: Bearer <JWT>` |

---

## 3. WebSocket Architecture

### 3.1 WebSocket Channels

```
ws://api/ws/
├── /market/{symbol}        # Real-time price stream
├── /orderbook/{symbol}     # Order book updates
├── /trades                 # User's trade notifications
├── /signals                # AI signal broadcasts
├── /portfolio              # Portfolio value updates
└── /notifications          # System alerts
```

### 3.2 Message Protocol

```json
{
  "channel": "market",
  "event": "price_update",
  "symbol": "AAPL",
  "data": {
    "price": 175.42,
    "volume": 1234567,
    "timestamp": "2024-01-15T14:30:00Z"
  },
  "sequence": 4582
}
```

### 3.3 Server-Side WebSocket Architecture

```mermaid
graph LR
    subgraph "WebSocket Server"
        Manager["Connection Manager"]
        Auth["WS Auth Middleware"]
        Router["Channel Router"]
    end

    subgraph "Channel Handlers"
        MH["Market Handler"]
        TH["Trade Handler"]
        SH["Signal Handler"]
    end

    subgraph "Data Sources"
        Redis["Redis Pub/Sub"]
        Feed["Market Feed"]
        Engine["Trading Engine"]
    end

    Client["Browser"] -->|"upgrade"| Auth
    Auth --> Manager
    Manager --> Router
    Router --> MH & TH & SH
    MH --> Feed
    TH --> Engine
    Redis -->|"events"| MH & TH & SH
```

**Connection Manager** responsibilities:
- Track active connections per user
- Channel subscription management
- Heartbeat / keep-alive (30s ping/pong)
- Graceful disconnect & reconnection handling
- Max 5 concurrent connections per user

---

## 4. Event-Driven Architecture

### 4.1 Event Bus (Redis Pub/Sub)

```mermaid
graph TB
    subgraph "Publishers"
        MarketSvc["Market Service"]
        TradingSvc["Trading Service"]
        AISvc["AI Service"]
        NewsSvc["News Service"]
    end

    subgraph "Event Bus (Redis Pub/Sub)"
        CH1["channel:market.price_updated"]
        CH2["channel:trading.order_filled"]
        CH3["channel:ai.signal_generated"]
        CH4["channel:news.sentiment_scored"]
    end

    subgraph "Subscribers"
        AIHandler["AI Feature Pipeline"]
        TradingHandler["Trading Engine"]
        PortfolioHandler["Portfolio Updater"]
        WSBroadcast["WebSocket Broadcaster"]
        NotifHandler["Notification Service"]
    end

    MarketSvc --> CH1
    TradingSvc --> CH2
    AISvc --> CH3
    NewsSvc --> CH4

    CH1 --> AIHandler & TradingHandler & WSBroadcast
    CH2 --> PortfolioHandler & WSBroadcast & NotifHandler
    CH3 --> TradingHandler & WSBroadcast & NotifHandler
    CH4 --> AIHandler & WSBroadcast
```

### 4.2 Core Domain Events

| Event | Publisher | Subscribers |
|---|---|---|
| `market.price_updated` | Market Service | AI Pipeline, Trading Engine, WS Broadcaster |
| `market.indicator_computed` | Market Service | AI Pipeline, WS Broadcaster |
| `trading.order_placed` | Trading Engine | Portfolio Manager, WS Broadcaster |
| `trading.order_filled` | Trading Engine | Portfolio Manager, WS Broadcaster, Notification |
| `trading.position_closed` | Trading Engine | Portfolio Manager, WS Broadcaster |
| `ai.signal_generated` | AI Service | Trading Engine, WS Broadcaster, Notification |
| `ai.model_retrained` | AI Service | WS Broadcaster, Notification |
| `news.article_ingested` | News Service | Sentiment Analyzer |
| `news.sentiment_scored` | News Service | AI Pipeline, WS Broadcaster |
| `portfolio.value_updated` | Portfolio Service | WS Broadcaster |
| `backtest.completed` | Backtest Engine | WS Broadcaster, Notification |

---

## 5. Paper Trading Engine Architecture

### 5.1 Execution Flow

```mermaid
sequenceDiagram
    participant User as Trader (UI)
    participant API as REST API
    participant Engine as Paper Engine
    participant Rules as Risk Rules
    participant Book as Order Book
    participant Portfolio as Portfolio Svc
    participant Bus as Event Bus

    User->>API: POST /orders (BUY AAPL 100 @ market)
    API->>Engine: submit_order(order)
    Engine->>Rules: validate(order, portfolio_state)
    Rules-->>Engine: PASS / REJECT

    alt Order Rejected
        Engine-->>API: OrderRejected(reason)
        API-->>User: 400 { error: "Insufficient balance" }
    end

    Engine->>Book: place_order(order)
    Book->>Book: match_against_market_price()
    Book-->>Engine: Fill(price, qty, timestamp)
    Engine->>Portfolio: update_position(fill)
    Engine->>Bus: emit("order_filled", fill)
    Bus-->>User: WS notification
    Engine-->>API: OrderFilled(fill_details)
    API-->>User: 201 { data: fill }
```

### 5.2 Paper Trading Components

| Component | Responsibility |
|---|---|
| **Order Validator** | Check balance, position limits, symbol validity |
| **Risk Manager** | Max position size, daily loss limits, exposure limits |
| **Matching Engine** | Simulates fills using last market price + configurable slippage |
| **Position Tracker** | Maintains open positions with real-time unrealized P&L |
| **Trade Logger** | Records every fill for audit trail |
| **Virtual Account** | Manages virtual cash balance and margin |

### 5.3 Broker Adapter Interface (Future-Proof)

```python
# Defined as a Python Protocol — no implementation coupling
class BrokerAdapter(Protocol):
    async def place_order(self, order: Order) -> OrderResult: ...
    async def cancel_order(self, order_id: str) -> bool: ...
    async def get_positions(self) -> list[Position]: ...
    async def get_account_balance(self) -> AccountBalance: ...
    async def subscribe_market_data(self, symbols: list[str]) -> AsyncIterator[MarketData]: ...
```

V1 ships `PaperBrokerAdapter`. Future versions add `ZerodhaAdapter`, `IBKRAdapter` etc. — same interface, no core changes needed.

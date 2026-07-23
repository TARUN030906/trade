# TradeMind AI — Database Schema & ER Diagrams

---

## 1. Database Strategy

| Database | Data Type | Rationale |
|---|---|---|
| **PostgreSQL 16** | Relational entities (users, orders, portfolios, watchlists, models) | ACID, complex queries, relations |
| **TimescaleDB** | Time-series (OHLCV, tick data, features, metrics) | Hypertables, continuous aggregates, compression |
| **Redis 7** | Ephemeral state (sessions, cache, event bus, real-time prices) | Sub-ms latency, Pub/Sub, TTL |

---

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ PORTFOLIOS : owns
    USERS ||--o{ WATCHLISTS : creates
    USERS ||--o{ API_KEYS : has
    USERS ||--o{ BACKTEST_RUNS : launches

    PORTFOLIOS ||--o{ ORDERS : contains
    PORTFOLIOS ||--o{ POSITIONS : holds
    PORTFOLIOS ||--o{ TRADES : records

    ORDERS ||--o{ TRADES : generates

    WATCHLISTS ||--o{ WATCHLIST_SYMBOLS : contains

    SYMBOLS ||--o{ OHLCV_DATA : has
    SYMBOLS ||--o{ FEATURES : computed_for
    SYMBOLS ||--o{ AI_SIGNALS : targets
    SYMBOLS ||--o{ NEWS_ARTICLES : mentioned_in
    SYMBOLS ||--o{ PATTERNS : detected_on

    AI_MODELS ||--o{ AI_SIGNALS : generates
    AI_MODELS ||--o{ MODEL_METRICS : tracked_by

    BACKTEST_RUNS ||--o{ BACKTEST_TRADES : produces
    BACKTEST_RUNS ||--o{ BACKTEST_METRICS : evaluated_by

    USERS {
        uuid id PK
        string email UK
        string username UK
        string password_hash
        string role
        jsonb preferences
        timestamp created_at
        timestamp updated_at
    }

    PORTFOLIOS {
        uuid id PK
        uuid user_id FK
        string name
        decimal initial_capital
        decimal current_cash
        decimal total_value
        string currency
        boolean is_active
        timestamp created_at
    }

    ORDERS {
        uuid id PK
        uuid portfolio_id FK
        string symbol
        string side
        string order_type
        decimal quantity
        decimal limit_price
        decimal stop_price
        string status
        string time_in_force
        timestamp placed_at
        timestamp filled_at
        timestamp cancelled_at
    }

    POSITIONS {
        uuid id PK
        uuid portfolio_id FK
        string symbol
        decimal quantity
        decimal avg_entry_price
        decimal current_price
        decimal unrealized_pnl
        decimal realized_pnl
        timestamp opened_at
        timestamp closed_at
    }

    TRADES {
        uuid id PK
        uuid order_id FK
        uuid portfolio_id FK
        string symbol
        string side
        decimal quantity
        decimal price
        decimal commission
        decimal slippage
        timestamp executed_at
    }

    SYMBOLS {
        string symbol PK
        string name
        string exchange
        string asset_type
        string sector
        string industry
        boolean is_active
        timestamp last_updated
    }

    WATCHLISTS {
        uuid id PK
        uuid user_id FK
        string name
        integer sort_order
        timestamp created_at
    }

    WATCHLIST_SYMBOLS {
        uuid id PK
        uuid watchlist_id FK
        string symbol FK
        integer sort_order
    }

    AI_MODELS {
        uuid id PK
        string name
        string model_type
        string version
        string stage
        string mlflow_run_id
        jsonb hyperparameters
        jsonb metrics
        string artifact_path
        timestamp trained_at
        timestamp promoted_at
    }

    AI_SIGNALS {
        uuid id PK
        uuid model_id FK
        string symbol
        string direction
        decimal confidence
        decimal predicted_move
        string timeframe
        jsonb features_snapshot
        timestamp generated_at
        timestamp expires_at
    }

    PATTERNS {
        uuid id PK
        string symbol
        string pattern_type
        decimal confidence
        jsonb coordinates
        string timeframe
        timestamp detected_at
    }

    NEWS_ARTICLES {
        uuid id PK
        string title
        string source
        string url UK
        text content
        decimal sentiment_score
        string sentiment_label
        timestamp published_at
        timestamp ingested_at
    }

    BACKTEST_RUNS {
        uuid id PK
        uuid user_id FK
        string strategy_name
        jsonb strategy_params
        date start_date
        date end_date
        string status
        jsonb results_summary
        timestamp created_at
        timestamp completed_at
    }

    BACKTEST_TRADES {
        uuid id PK
        uuid backtest_id FK
        string symbol
        string side
        decimal quantity
        decimal price
        timestamp executed_at
    }

    BACKTEST_METRICS {
        uuid id PK
        uuid backtest_id FK
        decimal total_return
        decimal sharpe_ratio
        decimal sortino_ratio
        decimal max_drawdown
        decimal win_rate
        integer total_trades
        decimal profit_factor
        decimal avg_trade_return
    }

    MODEL_METRICS {
        uuid id PK
        uuid model_id FK
        string metric_name
        decimal metric_value
        timestamp recorded_at
    }

    API_KEYS {
        uuid id PK
        uuid user_id FK
        string key_hash
        string label
        string permissions
        timestamp created_at
        timestamp expires_at
        timestamp last_used_at
    }
```

---

## 3. TimescaleDB Hypertables

### 3.1 OHLCV Data

```sql
-- Hypertable: ohlcv_1m (1-minute bars)
CREATE TABLE ohlcv_1m (
    time        TIMESTAMPTZ NOT NULL,
    symbol      TEXT NOT NULL,
    open        NUMERIC(12,4),
    high        NUMERIC(12,4),
    low         NUMERIC(12,4),
    close       NUMERIC(12,4),
    volume      BIGINT,
    vwap        NUMERIC(12,4)
);
SELECT create_hypertable('ohlcv_1m', 'time');
CREATE INDEX idx_ohlcv_1m_symbol_time ON ohlcv_1m (symbol, time DESC);

-- Continuous aggregates for higher timeframes
CREATE MATERIALIZED VIEW ohlcv_5m  WITH (timescaledb.continuous) AS ...;
CREATE MATERIALIZED VIEW ohlcv_15m WITH (timescaledb.continuous) AS ...;
CREATE MATERIALIZED VIEW ohlcv_1h  WITH (timescaledb.continuous) AS ...;
CREATE MATERIALIZED VIEW ohlcv_1d  WITH (timescaledb.continuous) AS ...;
```

### 3.2 Feature Store Table

```sql
CREATE TABLE features (
    time        TIMESTAMPTZ NOT NULL,
    symbol      TEXT NOT NULL,
    feature_set TEXT NOT NULL,   -- e.g., 'technical_v2', 'sentiment_v1'
    values      JSONB NOT NULL   -- feature vector as JSON
);
SELECT create_hypertable('features', 'time');
```

### 3.3 Compression & Retention

| Table | Compression After | Retention |
|---|---|---|
| `ohlcv_1m` | 7 days | 2 years |
| `ohlcv_5m` | 14 days | 5 years |
| `ohlcv_1d` | 30 days | Forever |
| `features` | 7 days | 1 year |
| `model_metrics` | 30 days | 2 years |

---

## 4. Redis Data Structures

| Key Pattern | Type | TTL | Purpose |
|---|---|---|---|
| `quote:{symbol}` | Hash | 30s | Latest price, volume, change |
| `orderbook:{symbol}` | Sorted Set | 10s | Bid/ask levels |
| `features:hot:{symbol}` | Hash | 1h | Pre-computed feature vectors |
| `session:{user_id}` | String | 24h | JWT session data |
| `rate_limit:{user_id}:{endpoint}` | String | 1min | Rate limit counter |
| `ws:connections:{user_id}` | Set | — | Active WebSocket connection IDs |
| `cache:portfolio:{portfolio_id}` | Hash | 5min | Cached portfolio summary |
| `signal:latest:{symbol}` | Hash | 1h | Latest AI signal |
| `channel:market.*` | Pub/Sub | — | Real-time event channels |
| `channel:trading.*` | Pub/Sub | — | Trading event channels |
| `channel:ai.*` | Pub/Sub | — | AI signal event channels |

---

## 5. Migration Strategy

- **Tool**: Alembic with async SQLAlchemy
- **Naming**: `YYYYMMDD_HHMM_description.py`
- **Policy**: Every schema change = migration. No manual DDL in production.
- **Rollback**: Every migration includes `downgrade()` function
- **CI gate**: Migrations must be reversible to pass CI

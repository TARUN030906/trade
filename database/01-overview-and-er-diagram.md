# TradeMind AI — Database Architecture Overview & ER Diagram

---

## 1. Database Strategy

| Database | Purpose | Data Type | Volume |
|---|---|---|---|
| **PostgreSQL 16** | Relational entities | Users, orders, portfolios, strategies, AI metadata | Moderate (millions of rows) |
| **TimescaleDB** | Time-series data | Ticks, OHLCV candles, features, option chain, metrics | Very High (millions of ticks/day) |
| **Redis 7** | Ephemeral state | Live prices, sessions, caches, queues, rate limits | In-memory, volatile |

### Design Principles

- **Third Normal Form** (3NF) for all PostgreSQL relational tables
- **Hypertables** for all time-series data (TimescaleDB)
- **Denormalization** only in materialized views for read-heavy query paths
- **UUID v7** for all primary keys (time-ordered for index performance)
- **Soft deletes** (`deleted_at TIMESTAMPTZ`) on critical entities
- **Audit timestamps** (`created_at`, `updated_at`) on every table
- **JSONB** for flexible metadata columns (preferences, parameters)
- **Enum types** via PostgreSQL enums or CHECK constraints

---

## 2. Complete Entity Relationship Diagram

```mermaid
erDiagram
    %% ===== CORE DOMAIN =====
    users ||--o{ user_sessions : has
    users ||--o{ api_keys : owns
    users ||--o{ subscriptions : subscribes
    users ||--o{ user_settings : configures
    users ||--o{ notifications : receives
    users ||--o{ feedback : submits

    %% ===== MARKET DOMAIN =====
    users ||--o{ watchlists : creates
    watchlists ||--o{ watchlist_symbols : contains
    instruments }o--o{ watchlist_symbols : listed_in
    instruments ||--o{ instrument_metadata : described_by

    %% ===== TRADING DOMAIN =====
    users ||--o{ portfolios : owns
    portfolios ||--o{ paper_orders : contains
    portfolios ||--o{ paper_positions : holds
    paper_orders ||--o{ paper_trades : generates
    paper_orders ||--o{ order_status_history : tracks
    paper_positions ||--o{ position_snapshots : snapshots
    users ||--o{ trade_journal_entries : writes

    %% ===== AI DOMAIN =====
    ai_models ||--o{ ai_model_versions : versioned_as
    ai_model_versions ||--o{ ai_predictions : generates
    ai_model_versions ||--o{ ai_training_runs : trained_in
    ai_training_runs ||--o{ training_metrics : evaluated_by
    ai_predictions }o--|| instruments : targets

    %% ===== STRATEGY DOMAIN =====
    users ||--o{ strategies : designs
    strategies ||--o{ strategy_conditions : composed_of
    strategies ||--o{ backtest_runs : tested_by
    backtest_runs ||--o{ backtest_trades : produces
    backtest_runs ||--o{ backtest_metrics : evaluated_by

    %% ===== NEWS DOMAIN =====
    news_articles ||--o{ news_instrument_links : references
    news_instrument_links }o--|| instruments : about

    %% ===== RISK DOMAIN =====
    users ||--o{ risk_profiles : configures
    portfolios ||--o{ risk_snapshots : assessed_by

    %% ===== SYSTEM DOMAIN =====
    users ||--o{ audit_logs : generates
    app_configurations ||--o{ config_history : versioned_by
```

---

## 3. Schema Organization

All tables are organized into PostgreSQL schemas:

| Schema | Tables | Purpose |
|---|---|---|
| `core` | users, user_sessions, api_keys, subscriptions, user_settings, notifications, feedback, audit_logs, app_configurations, config_history | Identity, auth, system config |
| `market` | instruments, instrument_metadata, watchlists, watchlist_symbols | Symbol registry, watchlists |
| `trading` | portfolios, paper_orders, paper_trades, paper_positions, order_status_history, position_snapshots, trade_journal_entries | Paper trading lifecycle |
| `ai` | ai_models, ai_model_versions, ai_predictions, ai_training_runs, training_metrics, feature_definitions | AI/ML metadata and results |
| `strategy` | strategies, strategy_conditions, backtest_runs, backtest_trades, backtest_metrics | Backtesting and strategy design |
| `news` | news_articles, news_instrument_links, news_sentiment_aggregates | News and sentiment |
| `risk` | risk_profiles, risk_snapshots | Risk management |
| `ts` | tick_data, ohlcv_1s, ohlcv_1m, option_chain_snapshots, features, model_inference_log, market_metrics | TimescaleDB hypertables |

---

## 4. Database Flow Diagram

```mermaid
graph TB
    subgraph "Ingest Layer"
        Feed["Market Data Feed (WebSocket)"]
        News_Feed["News APIs / RSS"]
        User_Actions["User Actions (REST/WS)"]
    end

    subgraph "Write Path"
        Feed -->|"ticks"| TS_Tick["ts.tick_data (hypertable)"]
        TS_Tick -->|"continuous aggregate"| TS_1s["ts.ohlcv_1s"]
        TS_1s -->|"continuous aggregate"| TS_1m["ts.ohlcv_1m"]
        TS_1m -->|"continuous aggregate"| TS_Higher["ts.ohlcv_5m → 1h → 1D → 1W → 1M"]

        Feed -->|"latest tick"| Redis_Quote["Redis: quote:{sym}"]
        Feed -->|"option data"| TS_OC["ts.option_chain_snapshots"]

        News_Feed -->|"articles"| PG_News["news.news_articles"]
        PG_News -->|"sentiment scored"| News_Agg["news.news_sentiment_aggregates"]

        User_Actions -->|"place order"| PG_Order["trading.paper_orders"]
        PG_Order -->|"fill"| PG_Trade["trading.paper_trades"]
        PG_Trade -->|"update"| PG_Position["trading.paper_positions"]
        PG_Position -->|"recalc"| PG_Portfolio["trading.portfolios"]
    end

    subgraph "AI Pipeline"
        TS_1m -->|"features"| TS_Features["ts.features"]
        TS_Features -->|"inference"| PG_Pred["ai.ai_predictions"]
        PG_Pred -->|"signal cache"| Redis_Signal["Redis: signal:{sym}"]
    end

    subgraph "Read Path"
        Redis_Quote -->|"sub-ms"| API["FastAPI"]
        TS_1m -->|"chart data"| API
        PG_Order -->|"order list"| API
        PG_Pred -->|"signals"| API
        API --> Client["Frontend"]
    end
```

---

## 5. Data Lifecycle

| Data Type | Hot (Redis) | Warm (PostgreSQL/TimescaleDB) | Cold (Compressed) | Archive |
|---|---|---|---|---|
| **Live Ticks** | Last tick (30s TTL) | Last 7 days raw | 7d–90d compressed | > 90d purged |
| **1s Candles** | — | Last 30 days | 30d–1y compressed | > 1y purged |
| **1m Candles** | — | Last 1 year | 1y–3y compressed | > 3y archival storage |
| **5m–1h Candles** | — | Last 3 years | 3y–10y compressed | Forever |
| **Daily Candles** | — | Forever | Never | Never |
| **Weekly/Monthly** | — | Forever | Never | Never |
| **Option Chain** | Last snapshot (60s) | Last 90 days | 90d–1y compressed | > 1y purged |
| **AI Features** | Hot features (1h) | Last 1 year | > 1y compressed | > 2y purged |
| **AI Predictions** | Latest signal (1h) | Forever | Never | Never |
| **News Articles** | — | Last 2 years | > 2y compressed | > 5y purged |
| **Paper Orders** | — | Forever | Never | Never |
| **User Sessions** | Active (24h TTL) | — | — | — |

---

## 6. Naming Conventions

| Element | Convention | Example |
|---|---|---|
| Tables | `snake_case`, plural | `paper_orders`, `ai_predictions` |
| Columns | `snake_case` | `created_at`, `instrument_id` |
| Primary Keys | `id` (UUID v7) | `id UUID PRIMARY KEY DEFAULT gen_random_uuid()` |
| Foreign Keys | `{referenced_table_singular}_id` | `user_id`, `portfolio_id` |
| Indexes | `idx_{table}_{columns}` | `idx_paper_orders_portfolio_id_status` |
| Unique | `uq_{table}_{columns}` | `uq_users_email` |
| Check | `ck_{table}_{column}` | `ck_paper_orders_side` |
| Enums | `{domain}_{name}_enum` | `trading_order_side_enum` |
| Timestamps | `_at` suffix | `created_at`, `filled_at`, `expired_at` |
| Boolean | `is_` or `has_` prefix | `is_active`, `has_2fa` |
| JSONB | descriptive noun | `parameters`, `preferences`, `metadata` |

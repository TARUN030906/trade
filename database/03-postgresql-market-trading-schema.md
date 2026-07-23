# TradeMind AI — PostgreSQL Market & Trading Schema

> Schemas: `market` + `trading` — Instruments, Watchlists, Portfolios, Orders, Positions, Trades, Journal

---

## 1. `market.instruments`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Instrument ID |
| `symbol` | VARCHAR(30) | NOT NULL, UNIQUE | Trading symbol (e.g., NIFTY, RELIANCE, NIFTY24JUL19800CE) |
| `display_name` | VARCHAR(100) | NOT NULL | Human-readable name |
| `exchange` | VARCHAR(10) | NOT NULL, CHECK IN ('NSE','BSE','MCX','NFO','BFO','CDS') | Exchange |
| `segment` | VARCHAR(20) | NOT NULL, CHECK IN ('equity','futures','options','commodity','currency','index') | Market segment |
| `instrument_type` | VARCHAR(10) | NOT NULL, CHECK IN ('EQ','FUT','CE','PE','IDX','COM') | Instrument type |
| `isin` | VARCHAR(12) | NULL | ISIN for equities |
| `lot_size` | INTEGER | NOT NULL, DEFAULT 1 | Lot size |
| `tick_size` | NUMERIC(10,4) | NOT NULL, DEFAULT 0.05 | Minimum price movement |
| `underlying_symbol` | VARCHAR(30) | NULL | For derivatives → underlying |
| `expiry_date` | DATE | NULL | Derivative expiry |
| `strike_price` | NUMERIC(12,2) | NULL | Option strike |
| `option_type` | VARCHAR(2) | NULL, CHECK IN ('CE','PE') | Call/Put |
| `sector` | VARCHAR(50) | NULL | Sector classification |
| `industry` | VARCHAR(100) | NULL | Industry classification |
| `is_tradeable` | BOOLEAN | NOT NULL, DEFAULT true | Currently tradeable |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Active listing |
| `last_updated` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Metadata refresh |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `uq_instruments_symbol` — UNIQUE on `symbol`
- `idx_instruments_exchange_segment` — BTREE on `(exchange, segment)`
- `idx_instruments_underlying` — BTREE on `underlying_symbol` WHERE `underlying_symbol IS NOT NULL`
- `idx_instruments_expiry` — BTREE on `expiry_date` WHERE `expiry_date IS NOT NULL`
- `idx_instruments_sector` — BTREE on `sector` WHERE `sector IS NOT NULL`
- `idx_instruments_search` — GIN on `display_name gin_trgm_ops` (trigram search)

---

## 2. `market.instrument_metadata`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Metadata ID |
| `instrument_id` | UUID | FK → instruments.id, NOT NULL, UNIQUE | Instrument ref |
| `market_cap` | NUMERIC(18,2) | NULL | Market capitalization |
| `pe_ratio` | NUMERIC(10,2) | NULL | Price/Earnings |
| `pb_ratio` | NUMERIC(10,2) | NULL | Price/Book |
| `dividend_yield` | NUMERIC(6,2) | NULL | Dividend yield % |
| `eps` | NUMERIC(12,2) | NULL | Earnings per share |
| `face_value` | NUMERIC(10,2) | NULL | Face value |
| `week_52_high` | NUMERIC(12,2) | NULL | 52-week high |
| `week_52_low` | NUMERIC(12,2) | NULL | 52-week low |
| `avg_volume_20d` | BIGINT | NULL | 20-day avg volume |
| `free_float` | NUMERIC(5,2) | NULL | Free float % |
| `promoter_holding` | NUMERIC(5,2) | NULL | Promoter holding % |
| `fii_holding` | NUMERIC(5,2) | NULL | FII holding % |
| `dii_holding` | NUMERIC(5,2) | NULL | DII holding % |
| `beta` | NUMERIC(6,3) | NULL | Beta coefficient |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last refresh |

**Indexes:**
- `uq_instrument_metadata_instrument_id` — UNIQUE on `instrument_id`

---

## 3. `market.watchlists`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Watchlist ID |
| `user_id` | UUID | FK → core.users.id, NOT NULL | Owner |
| `name` | VARCHAR(50) | NOT NULL | Watchlist name |
| `description` | VARCHAR(200) | NULL | Optional description |
| `is_default` | BOOLEAN | NOT NULL, DEFAULT false | Default watchlist |
| `sort_order` | SMALLINT | NOT NULL, DEFAULT 0 | Display order |
| `color` | VARCHAR(7) | NULL | Hex color label |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Constraints:**
- UNIQUE on `(user_id, name)` — no duplicate names per user
- Max 20 watchlists per user (enforced at application level)

**Indexes:**
- `idx_watchlists_user_id` — BTREE on `user_id`
- `uq_watchlists_user_name` — UNIQUE on `(user_id, name)`

---

## 4. `market.watchlist_symbols`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Entry ID |
| `watchlist_id` | UUID | FK → watchlists.id ON DELETE CASCADE, NOT NULL | Watchlist |
| `instrument_id` | UUID | FK → instruments.id, NOT NULL | Instrument |
| `sort_order` | SMALLINT | NOT NULL, DEFAULT 0 | Display order |
| `added_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Added time |

**Constraints:**
- UNIQUE on `(watchlist_id, instrument_id)` — no dupes per watchlist
- Max 50 symbols per watchlist (application level)

**Indexes:**
- `idx_watchlist_symbols_watchlist_id` — BTREE on `watchlist_id`
- `uq_watchlist_symbols_pair` — UNIQUE on `(watchlist_id, instrument_id)`

---

## 5. `trading.portfolios`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Portfolio ID |
| `user_id` | UUID | FK → core.users.id, NOT NULL | Owner |
| `name` | VARCHAR(50) | NOT NULL | Portfolio name |
| `initial_capital` | NUMERIC(14,2) | NOT NULL, DEFAULT 1000000.00 | Starting capital |
| `current_cash` | NUMERIC(14,2) | NOT NULL | Available cash |
| `total_invested` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | Total deployed |
| `total_value` | NUMERIC(14,2) | NOT NULL | Cash + holdings market value |
| `realized_pnl` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | Total realized P&L |
| `unrealized_pnl` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | Current unrealized P&L |
| `total_pnl` | NUMERIC(14,2) | GENERATED ALWAYS AS (realized_pnl + unrealized_pnl) STORED | Total P&L |
| `total_return_pct` | NUMERIC(8,4) | NOT NULL, DEFAULT 0 | Return % |
| `peak_value` | NUMERIC(14,2) | NOT NULL | Highest portfolio value (for drawdown) |
| `max_drawdown_pct` | NUMERIC(8,4) | NOT NULL, DEFAULT 0 | Max drawdown % |
| `total_trades` | INTEGER | NOT NULL, DEFAULT 0 | Trade count |
| `winning_trades` | INTEGER | NOT NULL, DEFAULT 0 | Win count |
| `losing_trades` | INTEGER | NOT NULL, DEFAULT 0 | Loss count |
| `win_rate` | NUMERIC(5,2) | NOT NULL, DEFAULT 0 |  Win % |
| `sharpe_ratio` | NUMERIC(6,3) | NULL | Rolling Sharpe |
| `sortino_ratio` | NUMERIC(6,3) | NULL | Rolling Sortino |
| `currency` | VARCHAR(3) | NOT NULL, DEFAULT 'INR' | Currency |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Active flag |
| `default_slippage_bps` | SMALLINT | NOT NULL, DEFAULT 5 | Default slippage |
| `default_commission_bps` | SMALLINT | NOT NULL, DEFAULT 3 | Default commission |
| `max_position_pct` | NUMERIC(5,2) | NOT NULL, DEFAULT 25.00 | Max single position % |
| `daily_loss_limit` | NUMERIC(14,2) | NULL | Daily loss limit |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_portfolios_user_id` — BTREE on `user_id`
- `idx_portfolios_is_active` — BTREE on `is_active`

---

## 6. `trading.paper_orders`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Order ID |
| `portfolio_id` | UUID | FK → portfolios.id, NOT NULL | Portfolio |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized symbol (performance) |
| `side` | VARCHAR(4) | NOT NULL, CHECK IN ('BUY','SELL') | Order side |
| `order_type` | VARCHAR(12) | NOT NULL, CHECK IN ('MARKET','LIMIT','STOP','STOP_LIMIT') | Order type |
| `product_type` | VARCHAR(10) | NOT NULL, DEFAULT 'CNC', CHECK IN ('CNC','MIS','NRML') | Product type |
| `quantity` | INTEGER | NOT NULL, CHECK > 0 | Order quantity |
| `filled_quantity` | INTEGER | NOT NULL, DEFAULT 0 | Filled so far |
| `pending_quantity` | INTEGER | GENERATED ALWAYS AS (quantity - filled_quantity) STORED | Remaining |
| `price` | NUMERIC(12,2) | NULL | Limit price |
| `trigger_price` | NUMERIC(12,2) | NULL | Stop trigger |
| `avg_fill_price` | NUMERIC(12,2) | NULL | Average fill price |
| `stop_loss` | NUMERIC(12,2) | NULL | Stop-loss price |
| `take_profit` | NUMERIC(12,2) | NULL | Take-profit price |
| `trailing_stop_pct` | NUMERIC(5,2) | NULL | Trailing stop % |
| `status` | VARCHAR(15) | NOT NULL, DEFAULT 'PENDING', CHECK IN ('PENDING','OPEN','PARTIALLY_FILLED','FILLED','CANCELLED','REJECTED','EXPIRED') | Status |
| `rejection_reason` | VARCHAR(200) | NULL | Rejection message |
| `time_in_force` | VARCHAR(3) | NOT NULL, DEFAULT 'DAY', CHECK IN ('DAY','GTC','IOC','FOK') | Validity |
| `slippage_bps` | SMALLINT | NOT NULL, DEFAULT 5 | Simulated slippage |
| `commission` | NUMERIC(10,2) | NOT NULL, DEFAULT 0 | Commission charged |
| `estimated_value` | NUMERIC(14,2) | NOT NULL | qty × price estimate |
| `filled_value` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | qty × fill_price |
| `source` | VARCHAR(15) | NOT NULL, DEFAULT 'MANUAL', CHECK IN ('MANUAL','AI_SIGNAL','STRATEGY','API') | Origin |
| `ai_signal_id` | UUID | NULL | FK → ai.ai_predictions.id if AI-triggered |
| `strategy_id` | UUID | NULL | FK → strategy.strategies.id if strategy-triggered |
| `notes` | TEXT | NULL | User notes |
| `placed_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Placement time |
| `filled_at` | TIMESTAMPTZ | NULL | Fill completion |
| `cancelled_at` | TIMESTAMPTZ | NULL | Cancellation time |
| `expired_at` | TIMESTAMPTZ | NULL | Expiry time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_paper_orders_portfolio_id_status` — BTREE on `(portfolio_id, status)` — primary query path
- `idx_paper_orders_instrument_id` — BTREE on `instrument_id`
- `idx_paper_orders_symbol` — BTREE on `symbol`
- `idx_paper_orders_placed_at` — BTREE on `placed_at DESC`
- `idx_paper_orders_status` — BTREE on `status`
- `idx_paper_orders_source` — BTREE on `source`

---

## 7. `trading.paper_trades` (Fills)

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Trade/fill ID |
| `order_id` | UUID | FK → paper_orders.id, NOT NULL | Parent order |
| `portfolio_id` | UUID | FK → portfolios.id, NOT NULL | Portfolio (denorm) |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized symbol |
| `side` | VARCHAR(4) | NOT NULL | BUY / SELL |
| `quantity` | INTEGER | NOT NULL, CHECK > 0 | Fill quantity |
| `price` | NUMERIC(12,2) | NOT NULL | Fill price |
| `value` | NUMERIC(14,2) | NOT NULL | qty × price |
| `commission` | NUMERIC(10,2) | NOT NULL, DEFAULT 0 | Commission |
| `slippage` | NUMERIC(10,2) | NOT NULL, DEFAULT 0 | Slippage cost |
| `net_value` | NUMERIC(14,2) | GENERATED ALWAYS AS (value + commission + slippage) STORED | Total cost |
| `realized_pnl` | NUMERIC(14,2) | NULL | P&L if closing trade |
| `executed_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Execution time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_paper_trades_order_id` — BTREE on `order_id`
- `idx_paper_trades_portfolio_id` — BTREE on `portfolio_id`
- `idx_paper_trades_symbol_executed_at` — BTREE on `(symbol, executed_at DESC)`
- `idx_paper_trades_executed_at` — BTREE on `executed_at DESC`

---

## 8. `trading.paper_positions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Position ID |
| `portfolio_id` | UUID | FK → portfolios.id, NOT NULL | Portfolio |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized symbol |
| `side` | VARCHAR(5) | NOT NULL, CHECK IN ('LONG','SHORT') | Position side |
| `quantity` | INTEGER | NOT NULL, CHECK > 0 | Current quantity |
| `avg_entry_price` | NUMERIC(12,2) | NOT NULL | Weighted avg entry |
| `current_price` | NUMERIC(12,2) | NOT NULL | Latest market price |
| `invested_value` | NUMERIC(14,2) | NOT NULL | qty × avg_entry |
| `market_value` | NUMERIC(14,2) | NOT NULL | qty × current_price |
| `unrealized_pnl` | NUMERIC(14,2) | NOT NULL | Market value - invested |
| `unrealized_pnl_pct` | NUMERIC(8,4) | NOT NULL | P&L percentage |
| `realized_pnl` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | Cumulative realized from partials |
| `stop_loss` | NUMERIC(12,2) | NULL | Active SL |
| `take_profit` | NUMERIC(12,2) | NULL | Active TP |
| `trailing_stop_pct` | NUMERIC(5,2) | NULL | Trailing stop % |
| `trailing_stop_price` | NUMERIC(12,2) | NULL | Computed trailing stop |
| `max_price_since_entry` | NUMERIC(12,2) | NULL | For trailing stop calc |
| `risk_pct` | NUMERIC(5,2) | NULL | % of portfolio at risk |
| `margin_used` | NUMERIC(14,2) | NOT NULL, DEFAULT 0 | Margin consumed |
| `status` | VARCHAR(10) | NOT NULL, DEFAULT 'OPEN', CHECK IN ('OPEN','CLOSED') | Position status |
| `opened_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Open time |
| `closed_at` | TIMESTAMPTZ | NULL | Close time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Constraints:**
- UNIQUE on `(portfolio_id, instrument_id)` WHERE `status = 'OPEN'` — one open position per instrument

**Indexes:**
- `idx_positions_portfolio_id_status` — BTREE on `(portfolio_id, status)`
- `idx_positions_symbol` — BTREE on `symbol`
- `idx_positions_status` — BTREE on `status`
- `uq_positions_open` — UNIQUE on `(portfolio_id, instrument_id)` WHERE `status = 'OPEN'`

---

## 9. `trading.order_status_history`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | History ID |
| `order_id` | UUID | FK → paper_orders.id, NOT NULL | Order |
| `from_status` | VARCHAR(15) | NULL | Previous status |
| `to_status` | VARCHAR(15) | NOT NULL | New status |
| `reason` | VARCHAR(200) | NULL | Transition reason |
| `metadata` | JSONB | NOT NULL, DEFAULT '{}' | Extra context |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Transition time |

**Indexes:**
- `idx_order_status_history_order_id` — BTREE on `order_id`

---

## 10. `trading.position_snapshots`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Snapshot ID |
| `position_id` | UUID | FK → paper_positions.id, NOT NULL | Position |
| `portfolio_id` | UUID | FK → portfolios.id, NOT NULL | Portfolio (denorm) |
| `symbol` | VARCHAR(30) | NOT NULL | Symbol |
| `quantity` | INTEGER | NOT NULL | Qty at snapshot time |
| `price` | NUMERIC(12,2) | NOT NULL | Market price |
| `market_value` | NUMERIC(14,2) | NOT NULL | Value |
| `unrealized_pnl` | NUMERIC(14,2) | NOT NULL | P&L |
| `snapshot_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Snapshot time |

**Indexes:**
- `idx_position_snapshots_position_id` — BTREE on `(position_id, snapshot_at DESC)`
- `idx_position_snapshots_portfolio_date` — BTREE on `(portfolio_id, snapshot_at DESC)`

> Snapshots are taken every 5 minutes and at EOD for equity curve computation.

---

## 11. `trading.trade_journal_entries`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Entry ID |
| `user_id` | UUID | FK → core.users.id, NOT NULL | Author |
| `trade_id` | UUID | FK → paper_trades.id, NULL | Linked trade (optional) |
| `order_id` | UUID | FK → paper_orders.id, NULL | Linked order |
| `position_id` | UUID | FK → paper_positions.id, NULL | Linked position |
| `symbol` | VARCHAR(30) | NULL | Related symbol |
| `title` | VARCHAR(100) | NOT NULL | Entry title |
| `body` | TEXT | NOT NULL | Markdown content |
| `tags` | TEXT[] | NOT NULL, DEFAULT '{}' | Categorization tags |
| `mood` | VARCHAR(15) | NULL, CHECK IN ('confident','neutral','anxious','frustrated','euphoric') | Emotional state |
| `lesson_learned` | TEXT | NULL | Key takeaway |
| `screenshot_urls` | TEXT[] | NOT NULL, DEFAULT '{}' | Chart screenshot links |
| `rating` | SMALLINT | NULL, CHECK BETWEEN 1 AND 5 | Self-rating of trade |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_trade_journal_user_id` — BTREE on `(user_id, created_at DESC)`
- `idx_trade_journal_symbol` — BTREE on `symbol`
- `idx_trade_journal_tags` — GIN on `tags`

---

## 12. `risk.risk_profiles`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Profile ID |
| `user_id` | UUID | FK → core.users.id, NOT NULL, UNIQUE | Owner |
| `max_position_pct` | NUMERIC(5,2) | NOT NULL, DEFAULT 25.00 | Max single position % |
| `max_sector_exposure_pct` | NUMERIC(5,2) | NOT NULL, DEFAULT 40.00 | Max sector % |
| `daily_loss_limit_pct` | NUMERIC(5,2) | NOT NULL, DEFAULT 5.00 | Daily loss limit % |
| `max_open_positions` | SMALLINT | NOT NULL, DEFAULT 10 | Max concurrent positions |
| `max_leverage` | NUMERIC(4,2) | NOT NULL, DEFAULT 1.00 | Max leverage (1.0 = none) |
| `max_correlation` | NUMERIC(4,2) | NOT NULL, DEFAULT 0.80 | Max portfolio correlation |
| `risk_tolerance` | VARCHAR(15) | NOT NULL, DEFAULT 'moderate', CHECK IN ('conservative','moderate','aggressive') | Risk profile |
| `auto_stop_loss` | BOOLEAN | NOT NULL, DEFAULT false | Auto SL on all new positions |
| `default_stop_loss_pct` | NUMERIC(5,2) | NULL | Default SL % |
| `default_take_profit_pct` | NUMERIC(5,2) | NULL | Default TP % |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `uq_risk_profiles_user_id` — UNIQUE on `user_id`

---

## 13. `risk.risk_snapshots`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Snapshot ID |
| `portfolio_id` | UUID | FK → trading.portfolios.id, NOT NULL | Portfolio |
| `total_exposure` | NUMERIC(14,2) | NOT NULL | Total invested |
| `cash_pct` | NUMERIC(5,2) | NOT NULL | Cash % |
| `largest_position_pct` | NUMERIC(5,2) | NOT NULL | Largest holding % |
| `sector_exposures` | JSONB | NOT NULL | `{sector: pct}` |
| `var_95` | NUMERIC(14,2) | NULL | Value at Risk (95%) |
| `var_99` | NUMERIC(14,2) | NULL | Value at Risk (99%) |
| `portfolio_beta` | NUMERIC(6,3) | NULL | Portfolio beta |
| `correlation_matrix` | JSONB | NULL | Symbol × symbol correlations |
| `risk_score` | SMALLINT | NOT NULL, CHECK BETWEEN 1 AND 10 | Overall risk (1=low) |
| `snapshot_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Capture time |

**Indexes:**
- `idx_risk_snapshots_portfolio_id` — BTREE on `(portfolio_id, snapshot_at DESC)`

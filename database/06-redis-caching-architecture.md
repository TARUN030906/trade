# TradeMind AI — Redis Caching Architecture

> Redis 7 — Ephemeral in-memory store for live data, sessions, caches, queues, and rate limiting.
>
> Redis is NOT a source of truth. All data is recoverable from PostgreSQL/TimescaleDB.

---

## 1. Redis Database Allocation

| DB | Purpose | Key Prefix | Estimated Keys |
|---|---|---|---|
| `0` | Live market data (quotes, snapshots) | `quote:`, `snapshot:`, `oc:` | 10K–50K |
| `1` | User sessions & auth | `session:`, `token:`, `otp:` | 1K–10K |
| `2` | Indicator & feature cache | `ind:`, `feat:` | 5K–20K |
| `3` | AI signal cache | `signal:`, `sentiment:` | 500–2K |
| `4` | Notification queue | `notif:`, `notif_queue:` | 1K–5K |
| `5` | Rate limiting | `rate:` | 1K–5K |
| `6` | Leaderboard & rankings | `lb:` | 100–500 |
| `7` | Application cache (misc) | `cache:`, `config:` | 100–1K |

---

## 2. DB 0 — Live Market Data

### 2.1 Live Quote Cache

**Key:** `quote:{symbol}`
**Type:** Hash
**TTL:** 30 seconds (auto-refreshed on every tick)

| Field | Example | Description |
|---|---|---|
| `ltp` | 19842.75 | Last traded price |
| `bid` | 19842.50 | Best bid |
| `ask` | 19843.00 | Best ask |
| `bid_qty` | 1500 | Bid quantity |
| `ask_qty` | 1200 | Ask quantity |
| `volume` | 12450000 | Cumulative volume |
| `oi` | 8950000 | Open interest |
| `oi_change` | +125000 | OI change |
| `high` | 19880.50 | Day high |
| `low` | 19790.00 | Day low |
| `open` | 19810.00 | Day open |
| `close` | 19805.25 | Previous close |
| `change` | 37.50 | Price change |
| `change_pct` | 0.19 | Change % |
| `vwap` | 19835.40 | VWAP |
| `trades` | 245000 | Trade count |
| `total_buy_qty` | 3200000 | Total buy side |
| `total_sell_qty` | 2900000 | Total sell side |
| `exchange_time` | 1721298600000 | Exchange timestamp (ms) |
| `updated_at` | 1721298601234 | Cache update timestamp |

**Update:** Every tick via WebSocket feed → `HSET quote:{symbol} ltp 19842.75 ...`

### 2.2 Market Snapshot Cache

**Key:** `snapshot:{exchange}:{segment}`
**Type:** Sorted Set
**TTL:** 60 seconds

| Score | Member | Description |
|---|---|---|
| `change_pct` (float) | `{symbol}:{ltp}:{change}:{volume}` | Sorted by change % |

**Usage:** Market watch table — top gainers/losers via `ZRANGEBYSCORE` / `ZREVRANGEBYSCORE`

### 2.3 Option Chain Live Cache

**Key:** `oc:{underlying}:{expiry}`
**Type:** Hash
**TTL:** 60 seconds

| Field | Value | Description |
|---|---|---|
| `{strike}:{type}:ltp` | 245.50 | Option LTP |
| `{strike}:{type}:bid` | 245.00 | Option bid |
| `{strike}:{type}:ask` | 246.00 | Option ask |
| `{strike}:{type}:oi` | 1250000 | Option OI |
| `{strike}:{type}:volume` | 45000 | Option volume |
| `{strike}:{type}:iv` | 14.25 | Implied vol |
| `{strike}:{type}:delta` | 0.45 | Delta |
| `{strike}:{type}:gamma` | 0.012 | Gamma |
| `{strike}:{type}:theta` | -5.20 | Theta |
| `{strike}:{type}:vega` | 8.40 | Vega |
| `spot` | 19842.75 | Underlying spot |
| `pcr` | 1.23 | Put-call ratio |
| `max_pain` | 19800 | Max pain strike |

### 2.4 Watchlist Price Cache

**Key:** `wl_prices:{user_id}:{watchlist_id}`
**Type:** Hash
**TTL:** 30 seconds

| Field | Value |
|---|---|
| `{symbol}` | `{ltp}:{change}:{change_pct}:{volume}` |

---

## 3. DB 1 — Sessions & Auth

### 3.1 User Session

**Key:** `session:{session_id}`
**Type:** Hash
**TTL:** 24 hours

| Field | Value | Description |
|---|---|---|
| `user_id` | UUID | User ID |
| `email` | string | User email |
| `role` | string | User role |
| `plan` | string | Subscription plan |
| `ip` | string | Login IP |
| `created_at` | timestamp | Session created |
| `last_activity` | timestamp | Last request |

### 3.2 Active Session Tracker

**Key:** `active_sessions:{user_id}`
**Type:** Set
**TTL:** None (managed by session creation/deletion)

Members: `{session_id_1}`, `{session_id_2}`, ...

**Usage:** Limit concurrent sessions, show active devices on profile page.

### 3.3 JWT Token Blacklist

**Key:** `token_blacklist:{jti}`
**Type:** String (value: `1`)
**TTL:** Token remaining lifetime

**Usage:** On logout/revoke, add JWT ID to blacklist. Auth middleware checks before allowing request.

### 3.4 OTP / 2FA Temporary Store

**Key:** `otp:{user_id}`
**Type:** String (value: hashed OTP)
**TTL:** 5 minutes

### 3.5 Password Reset Token

**Key:** `reset:{token_hash}`
**Type:** Hash
**TTL:** 15 minutes

| Field | Value |
|---|---|
| `user_id` | UUID |
| `created_at` | timestamp |

---

## 4. DB 2 — Indicator & Feature Cache

### 4.1 Computed Indicator Cache

**Key:** `ind:{symbol}:{timeframe}:{indicator}:{params}`
**Type:** String (JSON array of `[timestamp, value]` pairs)
**TTL:** Varies by timeframe

| Timeframe | TTL | Rationale |
|---|---|---|
| 1m–5m | 30 seconds | High-frequency, stale quickly |
| 15m–1h | 2 minutes | Moderate frequency |
| 1D+ | 30 minutes | Stable over the day |

**Example:** `ind:NIFTY:1D:RSI:14` → `[[1721260800, 58.3], [1721174400, 55.1], ...]`

### 4.2 Feature Cache (AI Input)

**Key:** `feat:{symbol}:{timeframe}`
**Type:** Hash (flat feature map)
**TTL:** 1 hour

| Field | Value |
|---|---|
| `rsi_14` | 58.3 |
| `macd` | 12.45 |
| `sma_50` | 19750.00 |
| `sentiment` | 0.72 |
| … | … |

---

## 5. DB 3 — AI Signal Cache

### 5.1 Active Signal

**Key:** `signal:{symbol}`
**Type:** Hash
**TTL:** Signal validity period (1h–1D)

| Field | Value |
|---|---|
| `prediction_id` | UUID |
| `direction` | BUY |
| `confidence` | 0.78 |
| `entry_price` | 175.00 |
| `target_price` | 182.00 |
| `stop_loss` | 170.00 |
| `risk_reward` | 2.3 |
| `model` | ENSEMBLE |
| `predicted_at` | timestamp |

### 5.2 Market Sentiment

**Key:** `sentiment:market`
**Type:** Hash
**TTL:** 15 minutes

| Field | Value |
|---|---|
| `overall_score` | 0.68 |
| `strong_buy` | 5 |
| `buy` | 7 |
| `neutral` | 3 |
| `sell` | 2 |
| `strong_sell` | 0 |

### 5.3 Symbol Sentiment

**Key:** `sentiment:{symbol}`
**Type:** Hash
**TTL:** 15 minutes

| Field | Value |
|---|---|
| `score` | 0.72 |
| `articles` | 8 |
| `positive` | 5 |
| `neutral` | 2 |
| `negative` | 1 |

---

## 6. DB 4 — Notification Queue

### 6.1 Notification Queue (FIFO)

**Key:** `notif_queue:{user_id}`
**Type:** List (RPUSH / LPOP)
**TTL:** None (consumed by frontend long-poll or WebSocket)

Members: JSON serialized notification objects

### 6.2 Unread Count

**Key:** `notif:unread:{user_id}`
**Type:** String (integer counter)
**TTL:** None (managed by increment/decrement)

### 6.3 Pending Alerts

**Key:** `alert:pending:{symbol}:{user_id}`
**Type:** Hash
**TTL:** Until triggered or 30 days

| Field | Value |
|---|---|
| `type` | price_above |
| `threshold` | 19900.00 |
| `created_at` | timestamp |

---

## 7. DB 5 — Rate Limiting

### 7.1 API Rate Limiter

**Key:** `rate:{user_id}:{path}:{window}`
**Type:** String (counter via INCR)
**TTL:** Window duration

| Window | Max Requests | Key Example |
|---|---|---|
| Per second | 10 | `rate:{uid}:api:1s` |
| Per minute | 300 | `rate:{uid}:api:1m` |
| Per hour | 5000 | `rate:{uid}:api:1h` |
| Per day | 50000 (Pro) / 10000 (Free) | `rate:{uid}:api:1d` |

**Pattern:** Sliding window counter using `INCR` + `EXPIRE` on first request.

### 7.2 WebSocket Connection Limit

**Key:** `rate:ws:{user_id}`
**Type:** String (counter)
**TTL:** None (managed on connect/disconnect)

Max WebSocket connections: 5 per user.

### 7.3 Login Attempt Limiter

**Key:** `rate:login:{ip}`
**Type:** String (counter)
**TTL:** 15 minutes

Max: 10 attempts per 15 minutes per IP.

---

## 8. DB 6 — Leaderboard

### 8.1 Paper Trading Leaderboard

**Key:** `lb:{period}:{metric}`
**Type:** Sorted Set
**TTL:** Refresh interval (5 minutes)

| Period | Metric | Score | Member |
|---|---|---|---|
| `daily` | `pnl_pct` | 2.34 | `{user_id}:{username}` |
| `weekly` | `return_pct` | 5.12 | `{user_id}:{username}` |
| `monthly` | `sharpe` | 1.82 | `{user_id}:{username}` |
| `alltime` | `total_return` | 12.5 | `{user_id}:{username}` |

**Usage:**
- `ZREVRANGE lb:daily:pnl_pct 0 9` → Top 10 today
- `ZRANK lb:monthly:return_pct {user_id}` → User's rank

---

## 9. DB 7 — Application Cache

### 9.1 Config Cache

**Key:** `config:{key}`
**Type:** String (JSON value)
**TTL:** 5 minutes

**Usage:** Cache `app_configurations` rows to avoid DB reads on every request.

### 9.2 Instrument Cache

**Key:** `cache:instruments:{exchange}`
**Type:** String (JSON array of instrument summaries)
**TTL:** 1 hour

### 9.3 Sector Data Cache

**Key:** `cache:sectors`
**Type:** String (JSON)
**TTL:** 30 minutes

### 9.4 Economic Calendar Cache

**Key:** `cache:calendar:{date}`
**Type:** String (JSON array of events)
**TTL:** 15 minutes

---

## 10. Redis Memory Optimization

| Technique | Implementation |
|---|---|
| **Key expiry** | Every key has TTL; no unbounded growth |
| **Hash ziplist** | Hash entries < 64 fields stay in ziplist (compact) |
| **String compression** | Avoid large JSON — prefer Hash fields |
| **Pipeline batching** | Group quote updates into PIPELINE commands |
| **RESP3 protocol** | Use client-side caching hints |
| **Memory policy** | `maxmemory-policy allkeys-lru` — evict LRU keys when memory full |
| **Estimated memory** | 2–4 GB for full production workload |

---

## 11. Redis Pub/Sub Channels

| Channel | Publisher | Subscriber | Payload |
|---|---|---|---|
| `tick:{symbol}` | Market Feed Service | WebSocket Gateway | Full tick JSON |
| `signal:{symbol}` | AI Inference Service | WebSocket Gateway, Notification Service | Signal JSON |
| `order:{user_id}` | Trading Engine | WebSocket Gateway | Order status update |
| `notification:{user_id}` | Various services | WebSocket Gateway | Notification JSON |
| `system:broadcast` | Admin | All connected clients | System announcements |

**Flow:**
```
Market Feed → Redis PUBLISH tick:NIFTY → WebSocket Gateway → Browser (per subscription)
```

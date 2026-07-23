# TradeMind AI — PostgreSQL Core Schema

> Schema: `core` — Users, Authentication, Subscriptions, Settings, Notifications, System

---

## 1. `core.users`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, DEFAULT uuid_generate_v7() | User identifier |
| `email` | VARCHAR(255) | NOT NULL, UNIQUE | Login email |
| `username` | VARCHAR(50) | NOT NULL, UNIQUE | Display name |
| `password_hash` | VARCHAR(255) | NOT NULL | bcrypt hash (12 rounds) |
| `full_name` | VARCHAR(100) | NOT NULL | Legal name |
| `role` | VARCHAR(20) | NOT NULL, DEFAULT 'trader', CHECK IN ('admin','trader','viewer') | Access role |
| `avatar_url` | VARCHAR(500) | NULL | Profile image URL |
| `phone` | VARCHAR(20) | NULL, UNIQUE | Phone number |
| `timezone` | VARCHAR(50) | NOT NULL, DEFAULT 'Asia/Kolkata' | User timezone |
| `currency` | VARCHAR(3) | NOT NULL, DEFAULT 'INR' | Preferred currency |
| `language` | VARCHAR(5) | NOT NULL, DEFAULT 'en' | UI language |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Account active flag |
| `is_email_verified` | BOOLEAN | NOT NULL, DEFAULT false | Email verified |
| `has_2fa` | BOOLEAN | NOT NULL, DEFAULT false | 2FA enabled |
| `totp_secret` | VARCHAR(64) | NULL | Encrypted TOTP secret |
| `last_login_at` | TIMESTAMPTZ | NULL | Last login time |
| `last_login_ip` | INET | NULL | Last login IP |
| `failed_login_count` | SMALLINT | NOT NULL, DEFAULT 0 | Consecutive failures |
| `locked_until` | TIMESTAMPTZ | NULL | Account lock expiry |
| `preferences` | JSONB | NOT NULL, DEFAULT '{}' | UI preferences blob |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |
| `deleted_at` | TIMESTAMPTZ | NULL | Soft delete |

**Indexes:**
- `uq_users_email` — UNIQUE on `email` WHERE `deleted_at IS NULL`
- `uq_users_username` — UNIQUE on `username` WHERE `deleted_at IS NULL`
- `idx_users_role` — BTREE on `role`
- `idx_users_is_active` — BTREE on `is_active`

---

## 2. `core.user_sessions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Session identifier |
| `user_id` | UUID | FK → users.id, NOT NULL | Owner |
| `refresh_token_hash` | VARCHAR(255) | NOT NULL, UNIQUE | SHA-256 of refresh token |
| `device_info` | VARCHAR(255) | NULL | Browser/OS info |
| `ip_address` | INET | NOT NULL | Session origin IP |
| `user_agent` | TEXT | NULL | Full user-agent |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Session valid |
| `last_activity_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last request |
| `expires_at` | TIMESTAMPTZ | NOT NULL | Token expiry |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `revoked_at` | TIMESTAMPTZ | NULL | Manual revocation |

**Indexes:**
- `idx_sessions_user_id` — BTREE on `user_id`
- `idx_sessions_refresh_token_hash` — UNIQUE on `refresh_token_hash`
- `idx_sessions_expires_at` — BTREE on `expires_at` (for cleanup)

---

## 3. `core.api_keys`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Key identifier |
| `user_id` | UUID | FK → users.id, NOT NULL | Owner |
| `key_prefix` | VARCHAR(8) | NOT NULL | First 8 chars (for display) |
| `key_hash` | VARCHAR(255) | NOT NULL, UNIQUE | SHA-256 of full key |
| `label` | VARCHAR(100) | NOT NULL | User-given label |
| `permissions` | JSONB | NOT NULL, DEFAULT '["read"]' | Scoped permissions |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Key active |
| `last_used_at` | TIMESTAMPTZ | NULL | Last API call |
| `last_used_ip` | INET | NULL | Last call IP |
| `request_count` | BIGINT | NOT NULL, DEFAULT 0 | Total requests made |
| `expires_at` | TIMESTAMPTZ | NULL | Optional expiry |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `revoked_at` | TIMESTAMPTZ | NULL | Revocation time |

**Indexes:**
- `idx_api_keys_user_id` — BTREE on `user_id`
- `uq_api_keys_key_hash` — UNIQUE on `key_hash`

---

## 4. `core.subscriptions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Subscription ID |
| `user_id` | UUID | FK → users.id, NOT NULL | Subscriber |
| `plan` | VARCHAR(20) | NOT NULL, CHECK IN ('free','pro','enterprise') | Plan tier |
| `status` | VARCHAR(20) | NOT NULL, CHECK IN ('active','cancelled','expired','past_due') | Sub status |
| `billing_cycle` | VARCHAR(10) | NOT NULL, CHECK IN ('monthly','annual') | Billing period |
| `amount` | NUMERIC(10,2) | NOT NULL | Price per period |
| `currency` | VARCHAR(3) | NOT NULL, DEFAULT 'INR' | Billing currency |
| `payment_provider` | VARCHAR(30) | NULL | Razorpay / Stripe |
| `external_subscription_id` | VARCHAR(100) | NULL | Provider sub ID |
| `features` | JSONB | NOT NULL, DEFAULT '{}' | Plan feature flags |
| `api_call_limit` | INTEGER | NOT NULL, DEFAULT 1000 | Monthly API limit |
| `backtest_limit` | INTEGER | NOT NULL, DEFAULT 10 | Monthly backtest limit |
| `current_period_start` | TIMESTAMPTZ | NOT NULL | Billing period start |
| `current_period_end` | TIMESTAMPTZ | NOT NULL | Billing period end |
| `trial_ends_at` | TIMESTAMPTZ | NULL | Trial expiry |
| `cancelled_at` | TIMESTAMPTZ | NULL | Cancellation time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_subscriptions_user_id` — BTREE on `user_id`
- `idx_subscriptions_status` — BTREE on `status`
- `idx_subscriptions_plan` — BTREE on `plan`

---

## 5. `core.user_settings`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Settings ID |
| `user_id` | UUID | FK → users.id, NOT NULL, UNIQUE | Owner |
| `theme` | VARCHAR(10) | NOT NULL, DEFAULT 'dark' | dark / light / system |
| `accent_color` | VARCHAR(20) | NOT NULL, DEFAULT 'blue' | UI accent |
| `font_size` | SMALLINT | NOT NULL, DEFAULT 14 | Base font size px |
| `sidebar_collapsed` | BOOLEAN | NOT NULL, DEFAULT false | Sidebar state |
| `default_timeframe` | VARCHAR(5) | NOT NULL, DEFAULT '1D' | Chart default |
| `default_chart_type` | VARCHAR(15) | NOT NULL, DEFAULT 'candlestick' | Chart type |
| `default_layout` | VARCHAR(5) | NOT NULL, DEFAULT '1x1' | Chart layout |
| `chart_max_bars` | INTEGER | NOT NULL, DEFAULT 1000 | Performance limit |
| `enable_animations` | BOOLEAN | NOT NULL, DEFAULT true | Animations on/off |
| `reduce_motion` | BOOLEAN | NOT NULL, DEFAULT false | Accessibility |
| `enable_sounds` | BOOLEAN | NOT NULL, DEFAULT false | Sound effects |
| `enable_notifications` | BOOLEAN | NOT NULL, DEFAULT true | Push notifications |
| `notification_types` | JSONB | NOT NULL, DEFAULT '{"orders":true,"signals":true,"news":false,"system":true}' | Per-type toggles |
| `quiet_hours_start` | TIME | NULL | Notification quiet start |
| `quiet_hours_end` | TIME | NULL | Notification quiet end |
| `market_data_refresh_ms` | INTEGER | NOT NULL, DEFAULT 1000 | Refresh interval |
| `data_prefetch` | BOOLEAN | NOT NULL, DEFAULT true | Pre-fetch data |
| `panel_sizes` | JSONB | NOT NULL, DEFAULT '{}' | Saved panel dimensions |
| `keyboard_shortcuts` | JSONB | NOT NULL, DEFAULT '{}' | Custom keybindings |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `uq_user_settings_user_id` — UNIQUE on `user_id`

---

## 6. `core.notifications`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Notification ID |
| `user_id` | UUID | FK → users.id, NOT NULL | Recipient |
| `type` | VARCHAR(20) | NOT NULL, CHECK IN ('trade','signal','news','system','alert') | Category |
| `severity` | VARCHAR(10) | NOT NULL, DEFAULT 'info', CHECK IN ('info','success','warning','error') | Severity |
| `title` | VARCHAR(200) | NOT NULL | Headline |
| `body` | TEXT | NOT NULL | Full message |
| `action_url` | VARCHAR(500) | NULL | Deep link |
| `action_label` | VARCHAR(50) | NULL | CTA text |
| `metadata` | JSONB | NOT NULL, DEFAULT '{}' | Contextual data |
| `is_read` | BOOLEAN | NOT NULL, DEFAULT false | Read state |
| `read_at` | TIMESTAMPTZ | NULL | Read time |
| `is_dismissed` | BOOLEAN | NOT NULL, DEFAULT false | Dismissed |
| `expires_at` | TIMESTAMPTZ | NULL | Auto-expire |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_notifications_user_id_is_read` — BTREE on `(user_id, is_read)` — primary query path
- `idx_notifications_user_id_created_at` — BTREE on `(user_id, created_at DESC)` — timeline
- `idx_notifications_type` — BTREE on `type`
- `idx_notifications_expires_at` — BTREE on `expires_at` WHERE `expires_at IS NOT NULL` (cleanup)

---

## 7. `core.feedback`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Feedback ID |
| `user_id` | UUID | FK → users.id, NOT NULL | Author |
| `category` | VARCHAR(30) | NOT NULL, CHECK IN ('bug','feature','improvement','other') | Type |
| `subject` | VARCHAR(200) | NOT NULL | Subject line |
| `body` | TEXT | NOT NULL | Description |
| `status` | VARCHAR(20) | NOT NULL, DEFAULT 'open', CHECK IN ('open','reviewed','implemented','closed') | Review status |
| `priority` | SMALLINT | NOT NULL, DEFAULT 3, CHECK BETWEEN 1 AND 5 | 1=critical, 5=low |
| `admin_notes` | TEXT | NULL | Internal notes |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Submitted |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_feedback_user_id` — BTREE on `user_id`
- `idx_feedback_status` — BTREE on `status`

---

## 8. `core.audit_logs`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Log ID |
| `user_id` | UUID | FK → users.id, NULL | Actor (NULL for system) |
| `action` | VARCHAR(50) | NOT NULL | e.g., 'user.login', 'order.placed' |
| `entity_type` | VARCHAR(50) | NOT NULL | e.g., 'paper_order', 'user' |
| `entity_id` | UUID | NULL | Affected entity ID |
| `changes` | JSONB | NULL | Before/after diff |
| `ip_address` | INET | NULL | Request IP |
| `user_agent` | TEXT | NULL | Browser info |
| `request_id` | UUID | NOT NULL | Correlation ID |
| `metadata` | JSONB | NOT NULL, DEFAULT '{}' | Additional context |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Event time |

**Indexes:**
- `idx_audit_logs_user_id` — BTREE on `user_id`
- `idx_audit_logs_entity` — BTREE on `(entity_type, entity_id)`
- `idx_audit_logs_action` — BTREE on `action`
- `idx_audit_logs_created_at` — BTREE on `created_at DESC`

> **Note**: Audit logs are append-only. No UPDATE or DELETE allowed. Consider partitioning by month for large volumes.

---

## 9. `core.app_configurations`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Config ID |
| `key` | VARCHAR(100) | NOT NULL, UNIQUE | Config key (dot-separated) |
| `value` | JSONB | NOT NULL | Config value |
| `data_type` | VARCHAR(20) | NOT NULL, CHECK IN ('string','number','boolean','json') | Value type hint |
| `description` | TEXT | NULL | Admin description |
| `is_sensitive` | BOOLEAN | NOT NULL, DEFAULT false | Mask in UI |
| `is_readonly` | BOOLEAN | NOT NULL, DEFAULT false | Immutable at runtime |
| `category` | VARCHAR(50) | NOT NULL, DEFAULT 'general' | Grouping |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `uq_app_configurations_key` — UNIQUE on `key`
- `idx_app_configurations_category` — BTREE on `category`

---

## 10. `core.config_history`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | History ID |
| `config_id` | UUID | FK → app_configurations.id, NOT NULL | Config ref |
| `old_value` | JSONB | NULL | Previous value |
| `new_value` | JSONB | NOT NULL | New value |
| `changed_by` | UUID | FK → users.id, NULL | Admin who changed |
| `reason` | TEXT | NULL | Change reason |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Change time |

**Indexes:**
- `idx_config_history_config_id` — BTREE on `config_id`

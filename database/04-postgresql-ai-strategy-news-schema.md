# TradeMind AI — PostgreSQL AI, Strategy & News Schema

> Schemas: `ai` + `strategy` + `news` — Models, Predictions, Features, Training, Backtesting, Strategies, News, Sentiment

---

## 1. `ai.ai_models`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Model ID |
| `name` | VARCHAR(50) | NOT NULL, UNIQUE | Model name (e.g., LSTM-PricePred) |
| `model_type` | VARCHAR(20) | NOT NULL, CHECK IN ('LSTM','TRANSFORMER','CNN','LIGHTGBM','XGBOOST','CATBOOST','ENSEMBLE','NLP') | Architecture |
| `description` | TEXT | NULL | Model purpose |
| `input_features` | JSONB | NOT NULL | Feature list + shapes |
| `output_type` | VARCHAR(20) | NOT NULL, CHECK IN ('classification','regression','multi-class') | Output type |
| `output_labels` | JSONB | NOT NULL, DEFAULT '["up","down","neutral"]' | Class labels |
| `target_variable` | VARCHAR(50) | NOT NULL | Prediction target |
| `prediction_horizon` | VARCHAR(10) | NOT NULL | e.g., '1D', '1h', '5m' |
| `min_confidence` | NUMERIC(4,2) | NOT NULL, DEFAULT 0.60 | Minimum actionable confidence |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Deployed for inference |
| `created_by` | UUID | FK → core.users.id, NULL | Creator |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `uq_ai_models_name` — UNIQUE on `name`
- `idx_ai_models_type` — BTREE on `model_type`
- `idx_ai_models_is_active` — BTREE on `is_active`

---

## 2. `ai.ai_model_versions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Version ID |
| `model_id` | UUID | FK → ai_models.id, NOT NULL | Parent model |
| `version` | VARCHAR(20) | NOT NULL | Semantic version (1.2.3) |
| `mlflow_run_id` | VARCHAR(50) | NULL | MLflow tracking ID |
| `artifact_path` | VARCHAR(500) | NOT NULL | Model artifact URI |
| `framework` | VARCHAR(20) | NOT NULL | pytorch / sklearn / lightgbm |
| `framework_version` | VARCHAR(20) | NOT NULL | Framework version |
| `hyperparameters` | JSONB | NOT NULL | Training hyperparams |
| `feature_importance` | JSONB | NULL | Feature importance scores |
| `accuracy` | NUMERIC(5,3) | NULL | Test accuracy |
| `precision_score` | NUMERIC(5,3) | NULL | Precision |
| `recall` | NUMERIC(5,3) | NULL | Recall |
| `f1_score` | NUMERIC(5,3) | NULL | F1 |
| `auc_roc` | NUMERIC(5,3) | NULL | AUC-ROC |
| `sharpe_backtest` | NUMERIC(6,3) | NULL | Sharpe from backtest |
| `training_dataset_size` | INTEGER | NULL | Training sample count |
| `training_duration_s` | INTEGER | NULL | Training wall time |
| `is_deployed` | BOOLEAN | NOT NULL, DEFAULT false | Currently serving |
| `deployed_at` | TIMESTAMPTZ | NULL | Deployment time |
| `decommissioned_at` | TIMESTAMPTZ | NULL | Retirement time |
| `status` | VARCHAR(15) | NOT NULL, DEFAULT 'trained', CHECK IN ('training','trained','deployed','decommissioned','failed') | Version status |
| `notes` | TEXT | NULL | Version notes |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Constraints:**
- UNIQUE on `(model_id, version)` — no duplicate versions

**Indexes:**
- `idx_model_versions_model_id` — BTREE on `model_id`
- `uq_model_versions_model_version` — UNIQUE on `(model_id, version)`
- `idx_model_versions_is_deployed` — BTREE on `is_deployed`
- `idx_model_versions_status` — BTREE on `status`

---

## 3. `ai.ai_training_runs`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Run ID |
| `model_version_id` | UUID | FK → ai_model_versions.id, NOT NULL | Model version |
| `run_type` | VARCHAR(15) | NOT NULL, CHECK IN ('initial','retrain','fine_tune','experiment') | Run type |
| `status` | VARCHAR(15) | NOT NULL, CHECK IN ('queued','running','completed','failed','cancelled') | Run status |
| `dataset_start` | TIMESTAMPTZ | NOT NULL | Training period start |
| `dataset_end` | TIMESTAMPTZ | NOT NULL | Training period end |
| `validation_split` | NUMERIC(3,2) | NOT NULL, DEFAULT 0.20 | Validation % |
| `test_split` | NUMERIC(3,2) | NOT NULL, DEFAULT 0.10 | Test % |
| `epochs` | INTEGER | NULL | Epochs run |
| `batch_size` | INTEGER | NULL | Batch size |
| `learning_rate` | NUMERIC(10,8) | NULL | Initial LR |
| `optimizer` | VARCHAR(20) | NULL | adam / sgd / adamw |
| `loss_function` | VARCHAR(30) | NULL | Loss function used |
| `final_train_loss` | NUMERIC(8,6) | NULL | Final training loss |
| `final_val_loss` | NUMERIC(8,6) | NULL | Final validation loss |
| `gpu_hours` | NUMERIC(6,2) | NULL | GPU hours consumed |
| `error_message` | TEXT | NULL | Failure reason |
| `started_at` | TIMESTAMPTZ | NULL | Start time |
| `completed_at` | TIMESTAMPTZ | NULL | Completion time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_training_runs_model_version_id` — BTREE on `model_version_id`
- `idx_training_runs_status` — BTREE on `status`

---

## 4. `ai.training_metrics`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Metric ID |
| `training_run_id` | UUID | FK → ai_training_runs.id, NOT NULL | Run |
| `epoch` | INTEGER | NOT NULL | Epoch number |
| `train_loss` | NUMERIC(8,6) | NOT NULL | Training loss |
| `val_loss` | NUMERIC(8,6) | NULL | Validation loss |
| `train_accuracy` | NUMERIC(5,3) | NULL | Training accuracy |
| `val_accuracy` | NUMERIC(5,3) | NULL | Validation accuracy |
| `learning_rate` | NUMERIC(10,8) | NULL | LR at this epoch |
| `extra_metrics` | JSONB | NOT NULL, DEFAULT '{}' | Additional metrics |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_training_metrics_run_epoch` — BTREE on `(training_run_id, epoch)`

---

## 5. `ai.ai_predictions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Prediction ID |
| `model_version_id` | UUID | FK → ai_model_versions.id, NOT NULL | Model version |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Target instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized symbol |
| `timeframe` | VARCHAR(5) | NOT NULL | Prediction timeframe |
| `direction` | VARCHAR(10) | NOT NULL, CHECK IN ('BUY','SELL','NEUTRAL') | Signal direction |
| `confidence` | NUMERIC(5,3) | NOT NULL, CHECK BETWEEN 0 AND 1 | Confidence score (0–1) |
| `entry_price` | NUMERIC(12,2) | NULL | Suggested entry |
| `target_price` | NUMERIC(12,2) | NULL | Target price |
| `stop_loss_price` | NUMERIC(12,2) | NULL | Stop loss |
| `risk_reward_ratio` | NUMERIC(4,2) | NULL | R:R ratio |
| `expected_return_pct` | NUMERIC(6,3) | NULL | Expected return % |
| `pattern_detected` | VARCHAR(50) | NULL | Pattern name |
| `pattern_confidence` | NUMERIC(5,3) | NULL | Pattern confidence |
| `indicator_confluence` | JSONB | NOT NULL, DEFAULT '{}' | Supporting indicators |
| `news_sentiment_score` | NUMERIC(4,3) | NULL | Sentiment input |
| `features_snapshot` | JSONB | NULL | Key features at prediction time |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Signal still valid |
| `outcome` | VARCHAR(10) | NULL, CHECK IN ('WIN','LOSS','EXPIRED','PENDING') | Actual result |
| `actual_return_pct` | NUMERIC(6,3) | NULL | Actual return % |
| `evaluated_at` | TIMESTAMPTZ | NULL | Result evaluation time |
| `expired_at` | TIMESTAMPTZ | NULL | Signal expiry |
| `predicted_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Prediction time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_predictions_instrument_id` — BTREE on `instrument_id`
- `idx_predictions_symbol_active` — BTREE on `(symbol, is_active)` — active signals query
- `idx_predictions_model_version_id` — BTREE on `model_version_id`
- `idx_predictions_predicted_at` — BTREE on `predicted_at DESC`
- `idx_predictions_direction_confidence` — BTREE on `(direction, confidence DESC)` — top signals
- `idx_predictions_outcome` — BTREE on `outcome` WHERE `outcome IS NOT NULL` — evaluation

---

## 6. `ai.feature_definitions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Feature ID |
| `name` | VARCHAR(50) | NOT NULL, UNIQUE | Feature name (e.g., rsi_14, sma_50_ratio) |
| `category` | VARCHAR(20) | NOT NULL, CHECK IN ('price','volume','momentum','volatility','sentiment','custom') | Feature category |
| `description` | TEXT | NULL | Feature description |
| `computation` | TEXT | NOT NULL | Computation formula / logic |
| `input_columns` | JSONB | NOT NULL | Required input columns |
| `output_type` | VARCHAR(10) | NOT NULL, CHECK IN ('float','int','bool','category') | Output data type |
| `normalization` | VARCHAR(15) | NOT NULL, DEFAULT 'none', CHECK IN ('none','min_max','z_score','log') | Normalization |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT true | Currently computed |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `uq_feature_definitions_name` — UNIQUE on `name`
- `idx_feature_definitions_category` — BTREE on `category`

---

## 7. `strategy.strategies`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Strategy ID |
| `user_id` | UUID | FK → core.users.id, NOT NULL | Author |
| `name` | VARCHAR(100) | NOT NULL | Strategy name |
| `description` | TEXT | NULL | Strategy description |
| `strategy_type` | VARCHAR(20) | NOT NULL, CHECK IN ('technical','fundamental','momentum','mean_reversion','sentiment','custom') | Type |
| `status` | VARCHAR(15) | NOT NULL, DEFAULT 'draft', CHECK IN ('draft','active','paused','archived') | Status |
| `parameters` | JSONB | NOT NULL, DEFAULT '{}' | Strategy parameters |
| `entry_conditions` | JSONB | NOT NULL | Entry rule blocks |
| `exit_conditions` | JSONB | NOT NULL | Exit rule blocks |
| `risk_management` | JSONB | NOT NULL, DEFAULT '{}' | SL, TP, position sizing rules |
| `target_timeframe` | VARCHAR(5) | NOT NULL, DEFAULT '1D' | Timeframe |
| `target_instruments` | JSONB | NULL | Instrument filter |
| `position_size_pct` | NUMERIC(5,2) | NOT NULL, DEFAULT 10.00 | Position size % of capital |
| `max_positions` | SMALLINT | NOT NULL, DEFAULT 5 | Max concurrent |
| `pseudocode` | TEXT | NULL | Auto-generated pseudocode |
| `is_deployed` | BOOLEAN | NOT NULL, DEFAULT false | Running in paper mode |
| `last_signal_at` | TIMESTAMPTZ | NULL | Last signal generated |
| `total_signals` | INTEGER | NOT NULL, DEFAULT 0 | Total signals |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Updated |

**Indexes:**
- `idx_strategies_user_id` — BTREE on `user_id`
- `idx_strategies_status` — BTREE on `status`

---

## 8. `strategy.strategy_conditions`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Condition ID |
| `strategy_id` | UUID | FK → strategies.id ON DELETE CASCADE, NOT NULL | Strategy |
| `condition_group` | VARCHAR(5) | NOT NULL, CHECK IN ('ENTRY','EXIT') | Entry or exit |
| `sort_order` | SMALLINT | NOT NULL | Evaluation order |
| `indicator` | VARCHAR(30) | NOT NULL | Indicator name |
| `indicator_params` | JSONB | NOT NULL, DEFAULT '{}' | Indicator parameters |
| `operator` | VARCHAR(20) | NOT NULL, CHECK IN ('crosses_above','crosses_below','greater_than','less_than','equals','between') | Comparison |
| `value` | NUMERIC(12,4) | NULL | Comparison value |
| `value_indicator` | VARCHAR(30) | NULL | Compare to another indicator |
| `logic_connector` | VARCHAR(3) | NOT NULL, DEFAULT 'AND', CHECK IN ('AND','OR') | Logic join |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_strategy_conditions_strategy_id` — BTREE on `(strategy_id, condition_group, sort_order)`

---

## 9. `strategy.backtest_runs`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Backtest ID |
| `strategy_id` | UUID | FK → strategies.id, NOT NULL | Strategy |
| `user_id` | UUID | FK → core.users.id, NOT NULL | Initiator |
| `name` | VARCHAR(100) | NULL | Optional run name |
| `status` | VARCHAR(12) | NOT NULL, DEFAULT 'queued', CHECK IN ('queued','running','completed','failed','cancelled') | Status |
| `start_date` | DATE | NOT NULL | Backtest start |
| `end_date` | DATE | NOT NULL | Backtest end |
| `initial_capital` | NUMERIC(14,2) | NOT NULL, DEFAULT 1000000.00 | Starting capital |
| `symbols` | JSONB | NOT NULL | Tested symbols |
| `timeframe` | VARCHAR(5) | NOT NULL | Data timeframe |
| `slippage_bps` | SMALLINT | NOT NULL, DEFAULT 5 | Slippage |
| `commission_bps` | SMALLINT | NOT NULL, DEFAULT 3 | Commission |
| `parameters` | JSONB | NOT NULL | Strategy params used |
| `progress_pct` | SMALLINT | NOT NULL, DEFAULT 0 | Progress 0–100 |
| `error_message` | TEXT | NULL | Failure reason |
| `started_at` | TIMESTAMPTZ | NULL | Run start |
| `completed_at` | TIMESTAMPTZ | NULL | Run end |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_backtest_runs_strategy_id` — BTREE on `strategy_id`
- `idx_backtest_runs_user_id` — BTREE on `user_id`
- `idx_backtest_runs_status` — BTREE on `status`

---

## 10. `strategy.backtest_metrics`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Metrics ID |
| `backtest_run_id` | UUID | FK → backtest_runs.id, NOT NULL, UNIQUE | Run |
| `total_return_pct` | NUMERIC(10,4) | NOT NULL | Total return % |
| `annualized_return_pct` | NUMERIC(8,4) | NULL | CAGR |
| `sharpe_ratio` | NUMERIC(6,3) | NULL | Sharpe |
| `sortino_ratio` | NUMERIC(6,3) | NULL | Sortino |
| `calmar_ratio` | NUMERIC(6,3) | NULL | Calmar |
| `max_drawdown_pct` | NUMERIC(8,4) | NULL | Max drawdown % |
| `avg_drawdown_pct` | NUMERIC(8,4) | NULL | Avg drawdown % |
| `max_drawdown_duration_days` | INTEGER | NULL | Longest drawdown |
| `total_trades` | INTEGER | NOT NULL | Trade count |
| `winning_trades` | INTEGER | NOT NULL | Wins |
| `losing_trades` | INTEGER | NOT NULL | Losses |
| `win_rate` | NUMERIC(5,2) | NOT NULL | Win % |
| `avg_win_pct` | NUMERIC(8,4) | NULL | Avg win % |
| `avg_loss_pct` | NUMERIC(8,4) | NULL | Avg loss % |
| `profit_factor` | NUMERIC(6,3) | NULL | Profit factor |
| `expectancy` | NUMERIC(10,4) | NULL | Expectancy per trade |
| `avg_trade_duration_hours` | NUMERIC(8,2) | NULL | Avg holding period |
| `max_consecutive_wins` | SMALLINT | NULL | Max win streak |
| `max_consecutive_losses` | SMALLINT | NULL | Max loss streak |
| `volatility_annual` | NUMERIC(8,4) | NULL | Annualized vol |
| `benchmark_return_pct` | NUMERIC(10,4) | NULL | Benchmark return |
| `alpha` | NUMERIC(8,4) | NULL | Alpha over benchmark |
| `beta` | NUMERIC(6,3) | NULL | Beta |
| `final_capital` | NUMERIC(14,2) | NOT NULL | Ending capital |
| `monthly_returns` | JSONB | NULL | Monthly returns breakdown |
| `equity_curve` | JSONB | NULL | Sampled equity curve |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `uq_backtest_metrics_run_id` — UNIQUE on `backtest_run_id`

---

## 11. `strategy.backtest_trades`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Trade ID |
| `backtest_run_id` | UUID | FK → backtest_runs.id ON DELETE CASCADE, NOT NULL | Run |
| `symbol` | VARCHAR(30) | NOT NULL | Symbol |
| `side` | VARCHAR(4) | NOT NULL | BUY / SELL |
| `entry_price` | NUMERIC(12,2) | NOT NULL | Entry price |
| `exit_price` | NUMERIC(12,2) | NOT NULL | Exit price |
| `quantity` | INTEGER | NOT NULL | Qty |
| `entry_at` | TIMESTAMPTZ | NOT NULL | Entry time |
| `exit_at` | TIMESTAMPTZ | NOT NULL | Exit time |
| `duration_hours` | NUMERIC(8,2) | NOT NULL | Holding duration |
| `pnl` | NUMERIC(14,2) | NOT NULL | Absolute P&L |
| `pnl_pct` | NUMERIC(8,4) | NOT NULL | P&L % |
| `commission` | NUMERIC(10,2) | NOT NULL | Commission |
| `slippage` | NUMERIC(10,2) | NOT NULL | Slippage |
| `exit_reason` | VARCHAR(20) | NOT NULL, CHECK IN ('SIGNAL','STOP_LOSS','TAKE_PROFIT','TRAILING_STOP','EXPIRY') | Exit trigger |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `idx_backtest_trades_run_id` — BTREE on `(backtest_run_id, entry_at)`

---

## 12. `news.news_articles`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Article ID |
| `external_id` | VARCHAR(100) | NOT NULL, UNIQUE | Source article ID (dedup key) |
| `headline` | VARCHAR(500) | NOT NULL | Headline |
| `summary` | TEXT | NULL | AI-generated summary |
| `body` | TEXT | NULL | Full text (if available) |
| `source` | VARCHAR(50) | NOT NULL | e.g., Reuters, Moneycontrol |
| `source_url` | VARCHAR(500) | NULL | Original URL |
| `author` | VARCHAR(100) | NULL | Author name |
| `category` | VARCHAR(30) | NOT NULL, CHECK IN ('earnings','macro','policy','sector','company','geopolitical','crypto','commodity','general') | Category |
| `sentiment_score` | NUMERIC(4,3) | NULL, CHECK BETWEEN -1 AND 1 | NLP sentiment (-1 to +1) |
| `sentiment_label` | VARCHAR(10) | NULL, CHECK IN ('positive','neutral','negative') | Sentiment bucket |
| `impact_score` | SMALLINT | NULL, CHECK BETWEEN 1 AND 10 | Market impact (1=low, 10=high) |
| `language` | VARCHAR(5) | NOT NULL, DEFAULT 'en' | Article language |
| `image_url` | VARCHAR(500) | NULL | Featured image |
| `is_featured` | BOOLEAN | NOT NULL, DEFAULT false | Featured story |
| `published_at` | TIMESTAMPTZ | NOT NULL | Publication time |
| `fetched_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Fetch time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Indexes:**
- `uq_news_articles_external_id` — UNIQUE on `external_id`
- `idx_news_articles_published_at` — BTREE on `published_at DESC`
- `idx_news_articles_category` — BTREE on `category`
- `idx_news_articles_sentiment` — BTREE on `sentiment_label`
- `idx_news_articles_source` — BTREE on `source`
- `idx_news_articles_headline_search` — GIN on `headline gin_trgm_ops` (text search)

---

## 13. `news.news_instrument_links`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Link ID |
| `article_id` | UUID | FK → news_articles.id ON DELETE CASCADE, NOT NULL | Article |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Instrument |
| `relevance_score` | NUMERIC(4,3) | NOT NULL, DEFAULT 0.5, CHECK BETWEEN 0 AND 1 | Relevance (0–1) |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Created |

**Constraints:**
- UNIQUE on `(article_id, instrument_id)`

**Indexes:**
- `idx_news_links_article_id` — BTREE on `article_id`
- `idx_news_links_instrument_id` — BTREE on `instrument_id`
- `uq_news_links_pair` — UNIQUE on `(article_id, instrument_id)`

---

## 14. `news.news_sentiment_aggregates`

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK | Aggregate ID |
| `instrument_id` | UUID | FK → market.instruments.id, NOT NULL | Instrument |
| `symbol` | VARCHAR(30) | NOT NULL | Denormalized |
| `period` | VARCHAR(5) | NOT NULL, CHECK IN ('1h','4h','1D','1W') | Aggregation period |
| `avg_sentiment` | NUMERIC(4,3) | NOT NULL | Average sentiment score |
| `article_count` | INTEGER | NOT NULL | Articles in period |
| `positive_count` | INTEGER | NOT NULL | Positive articles |
| `neutral_count` | INTEGER | NOT NULL | Neutral articles |
| `negative_count` | INTEGER | NOT NULL | Negative articles |
| `max_impact_score` | SMALLINT | NULL | Highest impact article |
| `period_start` | TIMESTAMPTZ | NOT NULL | Period start |
| `period_end` | TIMESTAMPTZ | NOT NULL | Period end |
| `computed_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Computation time |

**Constraints:**
- UNIQUE on `(instrument_id, period, period_start)`

**Indexes:**
- `idx_sentiment_agg_instrument_period` — BTREE on `(instrument_id, period, period_start DESC)`
- `uq_sentiment_agg` — UNIQUE on `(instrument_id, period, period_start)`

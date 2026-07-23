# TradeMind AI — AI/ML Module Architecture

---

## 1. AI System Overview

```mermaid
graph TB
    subgraph "Data Ingestion"
        MD["Market Data (OHLCV)"]
        News["News Articles"]
        Sentiment["Social Sentiment"]
    end

    subgraph "Feature Engineering"
        TA["Technical Indicators"]
        Stats["Statistical Features"]
        NLP_FE["NLP Embeddings"]
        Lag["Lag / Rolling Features"]
    end

    subgraph "Model Ensemble"
        LSTM["PyTorch LSTM"]
        TF["PyTorch Transformer"]
        CNN["PyTorch CNN (Patterns)"]
        LGBM["LightGBM"]
        XGB["XGBoost"]
        CB["CatBoost"]
    end

    subgraph "Aggregation"
        Meta["Meta-Learner (Stacking)"]
        Confidence["Confidence Scorer"]
    end

    subgraph "Output"
        Signals["Trading Signals"]
        Predictions["Price Predictions"]
        Patterns["Pattern Detections"]
        Risk["Risk Scores"]
    end

    subgraph "MLOps"
        MLflow["MLflow Tracking"]
        Registry["Model Registry"]
        Monitor["Model Monitor"]
    end

    MD --> TA & Stats & Lag
    News --> NLP_FE
    TA & Stats & Lag & NLP_FE --> LSTM & TF & LGBM & XGB & CB
    MD --> CNN
    LSTM & TF & CNN & LGBM & XGB & CB --> Meta
    Meta --> Confidence
    Confidence --> Signals & Predictions & Risk
    CNN --> Patterns
    LSTM & TF & CNN & LGBM & XGB & CB --> MLflow
    MLflow --> Registry
    Registry --> Monitor
```

---

## 2. Feature Engineering Pipeline

### 2.1 Feature Categories

| Category | Features | Library |
|---|---|---|
| **Price Action** | Returns, log returns, price ratios, gaps | pandas / numpy |
| **Technical** | SMA, EMA, RSI, MACD, BB, ATR, Stochastic, ADX, OBV, VWAP (50+) | pandas-ta / TA-Lib |
| **Statistical** | Rolling mean, std, skew, kurtosis, z-score, autocorrelation | scipy / numpy |
| **Volatility** | Historical vol, Parkinson, Garman-Klass, Yang-Zhang | numpy |
| **Volume** | Volume ratios, VWAP deviation, volume profile | pandas |
| **Lag** | Price lags (1-20), indicator lags, cross-lags | pandas |
| **Calendar** | Day of week, month, quarter, options expiry proximity | pandas |
| **NLP** | Sentiment score, topic embedding, news volume, headline vectors | Transformers |

### 2.2 Feature Store

```mermaid
graph LR
    Raw["Raw Market Data (TimescaleDB)"] --> Compute["Feature Compute Engine (Celery)"]
    Compute --> Store["Feature Store (Redis + TimescaleDB)"]
    Store --> Training["Training Pipeline"]
    Store --> Inference["Real-time Inference"]
```

- **Hot features** (last 24h): Redis hash per symbol
- **Warm features** (historical): TimescaleDB hypertable `features`
- Features are versioned — schema changes don't break old models

---

## 3. Model Architecture Details

### 3.1 Deep Learning Models (PyTorch)

**LSTM Network** — Sequence prediction for price direction
```
Input: (batch, seq_len=60, n_features)
→ LSTM(hidden=128, layers=2, dropout=0.3) + Attention
→ FC(128) → BatchNorm → ReLU → Dropout(0.3)
→ FC(3) → Softmax [UP, DOWN, NEUTRAL]
```

**Transformer Model** — Multi-head attention on time series
```
Input: (batch, seq_len=120, n_features)
→ Positional Encoding
→ TransformerEncoder(d_model=64, nhead=4, layers=3)
→ GlobalAvgPool → FC(64) → FC(3) → Softmax
```

**CNN Pattern Detector** — Chart pattern recognition
```
Input: OHLCV image (batch, 1, 64, 128) — 64-bar candlestick render
→ Conv2d(32, 3x3) → BN → ReLU → MaxPool
→ Conv2d(64, 3x3) → BN → ReLU → MaxPool
→ Conv2d(128, 3x3) → BN → ReLU → AdaptiveAvgPool
→ FC(256) → FC(num_patterns) → Sigmoid [multi-label]
```

Detected patterns: Head & Shoulders, Double Top/Bottom, Triangle, Flag, Cup & Handle, Wedge, Channel, etc.

### 3.2 Gradient Boosting Models

| Model | Strengths | Typical Hyperparameters |
|---|---|---|
| **LightGBM** | Speed, handles categoricals, large datasets | `n_est=1000, lr=0.05, depth=6, leaves=31` |
| **XGBoost** | Regularization, robustness | `n_est=800, lr=0.05, depth=6, subsample=0.8` |
| **CatBoost** | Categorical handling, ordered boosting | `n_est=1000, lr=0.03, depth=8` |

All boosting models use **purged K-fold cross-validation** to prevent look-ahead bias.

### 3.3 Ensemble Strategy (Meta-Learner)

```mermaid
graph TB
    subgraph "Level 0 — Base Models"
        M1["LSTM Prediction"]
        M2["Transformer Prediction"]
        M3["LightGBM Prediction"]
        M4["XGBoost Prediction"]
        M5["CatBoost Prediction"]
    end

    subgraph "Level 1 — Meta-Learner"
        Stack["Logistic Regression / Ridge"]
    end

    subgraph "Confidence Gate"
        Gate["Threshold Filter"]
    end

    M1 & M2 & M3 & M4 & M5 --> Stack
    Stack --> Gate
    Gate -->|"confidence ≥ 0.7"| Signal["Emit Signal"]
    Gate -->|"confidence < 0.7"| Skip["No Action"]
```

- Meta-learner trained on out-of-fold predictions from base models
- Only signals exceeding configurable confidence threshold are emitted
- Confidence = calibrated probability from meta-learner

---

## 4. Training & Retraining Pipeline

### 4.1 Pipeline Architecture

```mermaid
graph LR
    Trigger["Cron / Manual / Drift Trigger"] --> Fetch["Fetch Training Data"]
    Fetch --> FE["Feature Engineering"]
    FE --> Split["Purged Walk-Forward Split"]
    Split --> Train["Train All Models"]
    Train --> Eval["Evaluate (Sharpe, Hit Rate, MaxDD)"]
    Eval --> Compare["Compare vs Champion"]
    Compare -->|"Better"| Promote["Promote to Production"]
    Compare -->|"Worse"| Keep["Keep Champion"]
    Train --> Log["MLflow Log Metrics + Artifacts"]
```

### 4.2 Training Schedule

| Model Type | Retrain Frequency | Training Window |
|---|---|---|
| LSTM / Transformer | Weekly (Sunday night) | 2 years rolling |
| LightGBM / XGBoost / CatBoost | Daily (after market close) | 1 year rolling |
| CNN Pattern Detector | Bi-weekly | Full historical dataset |
| NLP Sentiment | Monthly | Latest corpus |

### 4.3 Model Evaluation Metrics

| Metric | Target |
|---|---|
| **Directional Accuracy** | > 55% |
| **Precision (BUY signals)** | > 60% |
| **Sharpe Ratio (simulated)** | > 1.5 |
| **Maximum Drawdown** | < 15% |
| **Information Coefficient (IC)** | > 0.05 |
| **Turnover** | < 30% daily |

---

## 5. MLOps with MLflow

### 5.1 Experiment Tracking

```
MLflow Experiments
├── trademind.lstm.AAPL
├── trademind.transformer.AAPL
├── trademind.lgbm.equity.us
├── trademind.xgb.equity.us
├── trademind.catboost.equity.us
├── trademind.cnn.patterns
├── trademind.ensemble.meta
└── trademind.sentiment.finbert
```

### 5.2 Model Lifecycle

```
Staging Pipeline:
  None → Development → Staging → Production → Archived

Each transition requires:
  - Automated evaluation gate (metrics above thresholds)
  - A/B shadow testing (new model runs alongside champion)
  - Drift detection before promotion
```

### 5.3 Model Monitoring

| Monitor | Description |
|---|---|
| **Prediction Drift** | KL divergence of prediction distribution vs baseline |
| **Feature Drift** | PSI (Population Stability Index) on input features |
| **Performance Decay** | Rolling hit rate / Sharpe falling below threshold |
| **Latency** | Inference time per model tracked in Prometheus |
| **Staleness** | Alert if model not retrained within scheduled window |

---

## 6. NLP / Sentiment Pipeline

```mermaid
graph LR
    Sources["News APIs / RSS Feeds"] --> Ingest["Ingestion Service"]
    Ingest --> Dedup["Deduplication"]
    Dedup --> NER["Named Entity Recognition"]
    NER --> Sentiment["FinBERT / DistilBERT Scoring"]
    Sentiment --> Aggregate["Symbol-level Aggregation"]
    Aggregate --> Store["Redis Cache + TimescaleDB"]
    Store --> Signal["Sentiment Signal → Event Bus"]
```

- **FinBERT** for financial-specific sentiment (HuggingFace `ProsusAI/finbert`)
- Sentiment scored on [-1.0, +1.0] scale (bearish → bullish)
- Aggregation: exponential-weighted moving average of article sentiments per symbol
- Event: `news.sentiment_scored` emitted when aggregate shifts significantly

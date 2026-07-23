# Market Screener & Intelligent Alert Platform — Overview & Components

> Real-time market scanning and alert delivery engine. Monitors price breakouts, volume, open interest, and technical conditions to deliver smart, deduplicated opportunities alerts.

---

## 1. Event-Driven Alert Delivery Pipeline

To prevent user fatigue from duplicate alerts, the platform avoids direct indicators-to-notification links. Instead, it filters events through an processing pipeline:

```
                            [ Live Market Tick Feed ]
                                        │
                                        ▼
                            ┌────────────────────────┐
                            │    Market Screeners    │
                            │ (Gainers, break levels)│
                            └───────────┬────────────┘
                                        │ High-Priority Matches
                                        ▼
                            ┌────────────────────────┐
                            │   Real-Time Scanners   │
                            │ (Crosses, news, risk)  │
                            └───────────┬────────────┘
                                        │ Evaluated Conditions
                                        ▼
                            ┌────────────────────────┐
                            │  Condition Evaluator   │
                            │  (AND/OR logical rules)│
                            └───────────┬────────────┘
                                        │
                                        ▼
                            ┌────────────────────────┐
                            │ Alert Decision Engine  │
                            │  (Attaches Quality)    │
                            └───────────┬────────────┘
                                        │ Unfiltered Alerts
                                        ▼
                            ┌────────────────────────┐
                            │Deduplication & Cooldown│
                            │ (Limits rates, sifts)  │
                            └───────────┬────────────┘
                                        │ Filtered Alerts
                                        ▼
                            ┌────────────────────────┐
                            │  Notification Manager  │
                            └───────────┬────────────┘
                                        │ Delivery
         ┌──────────────────────────────┼──────────────────────────────┐
         ▼                              ▼                              ▼
  ┌──────────────┐               ┌──────────────┐               ┌──────────────┐
  │  In-App Alert│               │Desktop Alert │               │Future Delivery│
  │ (Workspace)  │               │(WebSockets)  │               │(Webhooks/Push)│
  └──────────────┘               └──────────────┘               └──────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-screener-engine/
├── config/                          # Alert parameters
│   ├── settings.py                  # API nodes, rate limits cooldown formats
│   └── screener_profiles.json       # Predefined screeners criteria list
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App initializer
│   │
│   ├── screening/                   # Screeners & Scanners logic
│   │   ├── __init__.py
│   │   ├── screener.py              # Ingests scans profiles (Gainers/IV etc.)
│   │   └── scanner.py               # Evaluates active real-time conditions
│   │
│   ├── evaluator/                   # Condition evaluation engine
│   │   ├── __init__.py
│   │   └── evaluator_pipeline.py    # Logical execution engine
│   │
│   ├── decision/                    # Quality and decisions
│   │   ├── __init__.py
│   │   ├── decision_engine.py       # Validates and creates alerts
│   │   └── quality_scorer.py        # Compiles Alert Quality Score (AQS)
│   │
│   └── notifications/               # Delivery channels dispatcher
│       ├── __init__.py
│       ├── deduplicator.py          # Prevents user alerts fatigue
│       └── notification_manager.py  # Routes alerts to WebSockets
│
└── tests/
    ├── test_deduplicator.py
    └── test_quality_scorer.py
```

---

## 3. High-Level Execution flow

1. **Market Feed Scan**: Ticks, volume spikes, and technical indicators are fed into the `MarketScreener` and `RealTimeScanner`.
2. **Evaluate Conditions**: The `ConditionEvaluator` processes queries against combinations of trends, sentiment, and time filters.
3. **Score Quality (AQS)**: The quality scorer evaluates matching events, calculating a reliability score based on confirmations and news weightings.
4. **Deduplicate Notifications**: Apply rate-limiting rules and cooldown periods to compile alerts.
5. **Dispatch Alerts**: Publish details to active workspaces through in-app and desktop notifications.

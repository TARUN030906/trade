# Performance Analytics & Research Dashboard — Overview & Components

> Production-grade trading performance dashboard framework. Consolidates historical, strategy, portfolio, and AI evaluation data into interactive research workspaces.

---

## 1. Segmented Analytics Workspaces Architecture

Rather than loading all metrics onto a single dashboard (which causes slow load times), the engine splits data processing and visualization into specialized workspaces:

```
                            [ Historical Market Data ]
                                       │
                                       ▼
                             ┌──────────────────┐
                             │Analytics Pipeline│
                             └─────────┬────────┘
                                       │ Raw Time-Series Data
                                       ▼
  ┌────────────────────────────────────────────────────────────────────────┐
  │                            Workspaces Layer                            │
  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐   │
  │  │  Portfolio   │ │   Strategy   │ │ Risk         │ │AI Evaluation │   │
  │  │  Analytics   │ │  Analytics   │ │ Analytics    │ │  Analytics   │   │
  │  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘   │
  └─────────┼────────────────┼────────────────┼────────────────┼───────────┘
            │                │                │                │
            └────────────────┼────────────────┴────────────────┘
                             ▼ Compiled Performance Matrix
                     ┌──────────────────────────────────┐
                     │        Research Dashboard        │
                     │  (Interactive widgets / views)   │
                     └─────────────────┬────────────────┘
                                       │ Exports Output
                                       ▼
                     ┌──────────────────────────────────┐
                     │        Reports & Exports         │
                     │  (CSV, JSON, periodic summaries) │
                     └──────────────────────────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-performance-analytics/
├── config/                          # Configurations
│   ├── settings.py                  # Core endpoints, reporting options
│   └── dashboard_layouts.json       # Layout configurations for workspaces
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App bootstrapper
│   │
│   ├── pipeline/                    # Rollup processing
│   │   ├── __init__.py
│   │   └── data_pipeline.py         # Ingests history and builds cache rolls
│   │
│   ├── workspaces/                  # Specialized Workspaces
│   │   ├── __init__.py
│   │   ├── portfolio.py             # Equity, cash, drawdowns
│   │   ├── strategy.py              # Win/loss rates, regime metrics
│   │   ├── risk.py                  # VaR, Calmar, Sortino, heats
│   │   └── ai_evaluation.py         # Confidence Calibration, accuracy curves
│   │
│   ├── attribution/                 # Performance attribution
│   │   ├── __init__.py
│   │   └── attribution_engine.py    # Breaks down return by sector, regime, asset
│   │
│   ├── reporting/                   # Report Generation
│   │   ├── __init__.py
│   │   ├── report_generator.py      # Weekly, monthly reports
│   │   └── exporters.py             # CSV and JSON formatter
│   │
│   └── caching/                     # Redis coordinates
│       └── redis_analytics.py       # Redis DB 11 caching interface
│
└── tests/
    ├── test_aggregations.py
    └── test_attribution.py
```

---

## 3. Component Hierarchy Coordination Flow

1. **Ingest Historical Logs**: The `DataPipeline` reads historical trades, portfolios, and execution logs from TimescaleDB.
2. **Compute Rollups**: Incremental rollups compile indicators (e.g. drawdown curves, Sharpe ratios, prediction calibration curves).
3. **Resolve Workspace Queries**: Specific APIs query portfolio, strategy, risk, or AI workspaces.
4. **Export Reports**: The `ReportGenerator` compiles daily or monthly reports, exporting them to JSON, CSV, or Excel.

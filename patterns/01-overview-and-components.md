# Pattern Recognition Engine — Overview & Components

> Production-grade, asynchronous pattern scanning engine that processes real-time bar updates to identify, score, validate, and broadcast candlestick markers and chart formations.

---

## 1. Engine Topology & Component Diagram

Rather than scanning patterns inside a single complex program, the Pattern Recognition Engine separates detection into 4 specialized **Scanning Daemons**. These daemons scan incoming time-series datasets in parallel, passing candidate shapes to a validation block.

```
                           [ Live Market Data ]
                    (Tick / 1s / 1m / 1h / 1D Cache)
                                     │
       ┌──────────────────┬──────────┴──────────┬──────────────────┐
       ▼                  ▼                     ▼                  ▼
┌──────────────┐   ┌──────────────┐      ┌──────────────┐   ┌──────────────┐
│ Candlestick  │   │ Chart        │      │ Breakout     │   │ Market       │
│ Detector     │   │ Pattern Det. │      │ Detector     │   │ Structure    │
│ (Doji, Eng.) │   │ (Flags, H&S) │      │ (Retests)    │   │ (Swing, BoS) │
└──────┬───────┘   └──────┬───────┘      └──────┬───────┘   └──────┬───────┘
       │                  │                     │                  │
       └──────────────────┼─────────────────────┼──────────────────┘
                          │ Candidate Patterns Array
                          ▼
                   ┌────────────────────────────┐
                   │     Validation Engine      │
                   │ (Structure & Volume checks)│
                   └──────────────┬─────────────┘
                                  │ Checked Patterns
                                  ▼
                   ┌────────────────────────────┐
                   │ Historical Stats Engine    │
                   │ (Database success metrics) │
                   └──────────────┬─────────────┘
                                  │ Scored & Rated Pattern
                                  ▼
                   ┌────────────────────────────┐
                   │ Pattern Evidence Aggregator│
                   │(Multi-timeframe confluences)│
                   └──────────────┬─────────────┘
                                  │ Broadcast Payload
                                  ▼
                   ┌────────────────────────────┐
                   │ Pattern Intelligence Output│
                   │ (Redis Pub/Sub Dispatcher) │
                   └──────────────┬─────────────┘
                                  │
         ┌────────────────────────┼────────────────────────┐
         ▼                        ▼                        ▼
  [ Chart Overlays ]     [ Decision Engine ]      [ AI Assistant UI ]
```

---

## 2. Directory & Domain Project Structure

```
trademind-patterns/
├── config/                          # Pattern rules configurations
│   ├── settings.py                  # Threshold limits (wicks, tolerance ranges)
│   └── templates/                   # Base pattern geometries configurations
│
├── src/
│   ├── __init__.py
│   ├── main.py                      # Engine entrypoint & loops
│   │
│   ├── detectors/                   # Specialized Scanning modules
│   │   ├── __init__.py
│   │   ├── base_detector.py         # Abstract parent class
│   │   ├── candlestick_detector.py  # Hammer, Engulfing, Morning Star
│   │   ├── chart_pattern_detector.py # Triangles, H&S, Channels
│   │   ├── breakout_detector.py     # Range breaks, false breakouts
│   │   └── structure_detector.py    # Swing pivots, BoS, ChoCH
│   │
│   ├── validation/                  # Filtering and constraints
│   │   ├── __init__.py
│   │   └── validator.py             # Volume verification & trend checks
│   │
│   ├── scoring/                     # Quality ranking models
│   │   ├── __init__.py
│   │   └── scorer.py                # Computes score from context and history
│   │
│   ├── analytics/                   # Historical stats trackers
│   │   ├── __init__.py
│   │   └── stats_logger.py          # Write occurrences to Postgres, track hit rates
│   │
│   ├── plugins/                     # Advanced Plugin Extension Hooks
│   │   ├── __init__.py
│   │   ├── base_plugin.py           # Custom plugin interface
│   │   ├── harmonics_plugin.py      # Butterfly, Gartley shape scans
│   │   ├── elliott_plugin.py        # Elliott Wave candidate structures
│   │   ├── wyckoff_plugin.py        # Accumulation/Distribution schema tracker
│   │   └── market_profile_plugin.py # Value Area / TPO profile concepts
│   │
│   └── queue/                       # Message routing
│       └── event_router.py          # Publish JSON intelligence to event channel
│
└── tests/
    ├── test_detectors.py
    └── test_plugins.py
```

---

## 3. General Ingest & Flow Sequence

1. **Ingest**: A dynamic ingestion loop registers bars from Redis Pub/Sub channels matching the watchlists.
2. **Scatter**: Incoming datasets are pushed into the 4 specialized scanner daemons.
3. **Validate**: The `ValidationEngine` checks candidates against filtering metrics:
   - Evaluates if there is volume validation for breakouts.
   - Evaluates if the trend direction aligns with the candlestick pattern context.
4. **Rate**: The `HistoricalStatsEngine` scans database tables (`market.chart_patterns`) to retrieve success ratings (hit rates) for matches in the current symbol/timeframe.
5. **Consolidate & Publish**: The `PatternEvidenceAggregator` packages indicators and broadcasts them to the active event bus under a target latency of $<100$ milliseconds.

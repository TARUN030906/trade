# AI Decision Support Engine — Overview & Components

> Institutional-grade quantitative research framework that aggregates multi-source analysis evidence, resolves structural pricing conflicts, measures confluence quality, and publishes explainable decision intelligence.

---

## 1. Engine Topology & Component Diagram

Rather than linking raw indicators directly to execution commands, the system maps data through a multi-tier **Evidence Pipeline**. Each phase remains independent, allowing researchers to tweak confidence mathematical layers or add news/options indicators without disrupting the underlying message bus.

```
┌────────────────────────────────────────────────────────┐
│                   ANALYSIS MODULES                     │
│ (Indicators, Patterns, Market Structure, Volume, etc.)  │
└──────────────────────────┬─────────────────────────────┘
                           │ Raw Evidence Packs
                           ▼
┌────────────────────────────────────────────────────────┐
│                     Evidence Bus                       │
│    (Redis Pub/Sub: `evidence:stream` message queue)    │
└──────────────────────────┬─────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│                   Evidence Aggregator                  │
│       (Duplicate removal, grouping, and packaging)     │
└──────────────────────────┬─────────────────────────────┘
                           │ Aggregated Evidence Array
                           ▼
┌────────────────────────────────────────────────────────┐
│                    Conflict Resolver                   │
│      (Logic resolver matrices: trend vs divergence)    │
└──────────────────────────┬─────────────────────────────┘
                           │ Cleaned & Resolved Evidence
                           ▼
┌────────────────────────────────────────────────────────┐
│                    Confidence Engine                   │
│   (Calculates quality, clarity, and stability metrics) │
└──────────────────────────┬─────────────────────────────┘
                           │ Score Matrix
                           ▼
┌────────────────────────────────────────────────────────┐
│                 Explainability Engine                  │
│     (Compiles NLP summaries and risk disclosures)      │
└──────────────────────────┬─────────────────────────────┘
                           │ Decision Intelligence Payload
                           ▼
┌────────────────────────────────────────────────────────┐
│                  Decision Intelligence                 │
│         (Event Bus Broadcast Channel: `decision:*`)    │
└───────────────────────────┬────────────────────────────┘
                            │
        ┌───────────────────┼────────────────────┐
        ▼                   ▼                    ▼
[ AI Assistant UI ] [ Chart Overlays ] [ Paper Trading Engine ]
```

---

## 2. Directory & Domain Project Structure

```
trademind-decision-engine/
├── config/                          # Decision engine rules
│   ├── settings.py                  # Weight matrices, threshold limits
│   └── conflict_rules.json          # Conflict rules configurations
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # Application bootstrap
│   │
│   ├── core/                        # Modular Execution Pipeline
│   │   ├── __init__.py
│   │   ├── aggregator.py            # Evidence Aggregation logic
│   │   ├── conflict_resolver.py     # Conflict evaluation matrices
│   │   ├── confidence_engine.py     # Quantitative score calculations
│   │   └── explainability_engine.py # NLP generation & risk templates
│   │
│   ├── models/                      # Common Data Schemas
│   │   ├── __init__.py
│   │   ├── evidence.py              # Structure schemas for evidence packets
│   │   └── decision_output.py       # Final intelligence JSON contracts
│   │
│   ├── caching/                     # Caching strategies
│   │   └── redis_cache.py           # Redis DB 4 caching methods
│   │
│   └── queue/                       # Event Bus Interfaces
│       ├── listener.py              # Subscribes to evidence streams
│       └── publisher.py             # Publishes scored decisions
│
└── tests/
    ├── test_aggregator.py
    ├── test_conflict_resolver.py
    └── test_confidence.py
```

---

## 3. High-Level Engine Process Flow

1. **Ingest**: The `listener` thread consumes raw evidence packets published to the `evidence:stream` canal.
2. **Aggregate**: `EvidenceAggregator` sorts packets by symbol, groups duplicates, and aligns timestamps across frames.
3. **Resolve**: `ConflictResolver` checks for contradiction loops (e.g. Price breakouts accompanied by dropping volume), appending context explainers.
4. **Score**: `ConfidenceEngine` calculates the overall quality score by analyzing dataset completeness.
5. **Formulate**: `ExplainabilityEngine` compiles markdown reasoning lists highlighting risk factors.
6. **Publish**: The processed Decision Intelligence block is broadcast to Redis Pub/Sub channel `decision:{symbol}` under 50ms processing latency.

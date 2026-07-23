# Financial News Intelligence Engine — Overview & Components

> Continuous natural language processing pipeline that ingests, normalizes, clusters, and analyzes geopolitical and corporate event streams to output structured news evidence.

---

## 1. Engine Topology & Component Diagram

Rather than evaluating articles in isolation—which causes duplicate alerts when multiple publishers report the same story—the engine clusters articles into canonical **Market Events**.

```
              ┌────────────────────────────────────────────────┐
              │                  NEWS SOURCES                  │
              │  (RSS Feeds, Exchange APIs, Corporate Filings) │
              └───────────────────────┬────────────────────────┘
                                      │ Raw Protocols
                                      ▼
              ┌────────────────────────────────────────────────┐
              │             News Ingestion Adapters            │
              │    (Polymorphic providers: Reuters, Bloomberg) │
              └───────────────────────┬────────────────────────┘
                                      │ Normalized Article Objects
                                      ▼
              ┌────────────────────────────────────────────────┐
              │             Duplicate Removal Layer            │
              │    (Title minhash & URL signature detection)   │
              └───────────────────────┬────────────────────────┘
                                      │ Unique Articles
                                      ▼
              ┌────────────────────────────────────────────────┐
              │                Event Clustering                │
              │  (Vector similarity groupings: TF-IDF/SBERT)   │
              └───────────────────────┬────────────────────────┘
                                      │ Canonical Event (e.g. Fed Rate hike)
                                      ▼
              ┌────────────────────────────────────────────────┐
              │            Semantic Analyzer Engine            │
              │   (Entity extraction, sector mapping, categs)  │
              └───────────────────────┬────────────────────────┘
                                      │ Mapped Event Coordinates
                                      ▼
              ┌────────────────────────────────────────────────┐
              │               Sentiment Analysis               │
              │ (Financial classification: Pos/Neg/Neu strengths)│
              └───────────────────────┬────────────────────────┘
                                      │ Sentiment Score Vector
                                      ▼
              ┌────────────────────────────────────────────────┐
              │                Impact Analysis                 │
              │      (Estimates duration, severity, urgency)   │
              └───────────────────────┬────────────────────────┘
                                      │ Structured News Evidence
                                      ▼
              ┌────────────────────────────────────────────────┐
              │                Evidence Engine                 │
              │       (Publishes to Decision Support Engine)  │
              └───────────────────────┬────────────────────────┘
                                      │
         ┌────────────────────────────┼────────────────────────────┐
         ▼                            ▼                            ▼
[ Decision Support Engine ]  [ Alert Engine ]         [ AI Assistant Chat ]
```

---

## 2. Directory & Domain Project Structure

```
trademind-news-engine/
├── config/                          # Configuration files
│   ├── settings.py                  # Token parameters, thresholds
│   └── categories_config.json       # Sector mappings, keyword maps
│
├── src/
│   ├── __init__.py
│   ├── main.py                      # Service initiation
│   │
│   ├── adapters/                    # Morphic Source Adapters
│   │   ├── __init__.py
│   │   ├── base_adapter.py          # Abstract adapter block
│   │   ├── reuters_adapter.py
│   │   ├── econ_calendar_adapter.py
│   │   └── filing_adapter.py
│   │
│   ├── pipelines/                   # Step-by-Step Transformations
│   │   ├── __init__.py
│   │   ├── normalizer.py            # Converts source to canonical schema
│   │   ├── deduplicator.py          # Title similarity minhash matcher
│   │   ├── entity_extractor.py      # NER Named Entity Recognition
│   │   └── instrument_mapper.py     # Maps company to stock symbols
│   │
│   ├── clustering/                  # Grouping engines
│   │   ├── __init__.py
│   │   └── event_clusterer.py       # TF-IDF & sentence-transformers loops
│   │
│   ├── models/                      # NLP Processing models
│   │   ├── __init__.py
│   │   ├── sentiment.py             # Rule-based / FinBERT classifier
│   │   └── impact.py                # Volatility-duration estimators
│   │
│   └── queue/                       # Event Bus routers
│       └── broker_dispatch.py       # Routes payload output to Redis
│
└── tests/
    ├── test_adapters.py
    ├── test_clustering.py
    └── test_nlp.py
```

---

## 3. High-Level Ingestion Flow

1. **Poll / Stream**: Dynamic adapters poll source endpoints at rates defined in configurations (e.g. economic calendar checks every 10 seconds).
2. **Normalize**: The raw raw data is read and output matching the standardized fields layout.
3. **De-duplicate**: Checks active Redis caches to discard raw duplication signals.
4. **Cluster**: Articles whose semantic vectors overlap by $\ge 82\%$ are grouped under one overarching **News Event**.
5. **Classify & Map**: Sentiment ratings list positive/negative parameters, mapping stocks directly to watchlists.
6. **Publish**: Pushes structured payloads onto the event bus channel `news:events` inside $<120$ms.

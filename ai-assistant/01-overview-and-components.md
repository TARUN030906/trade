# AI Research Assistant — Overview & Components

> Institutional-grade market research copilot. Uses a Retrieval-Augmented Generation (RAG) pipeline to query platform metrics and generate explainable answers without executing trades.

---

## 1. Retrieval-Augmented Research Pipeline

Rather than relying on general model knowledge, the AI Assistant acts as a reasoning layer on top of TradeMind's specialized services. User queries flow through intent detection, context enrichment, and evidence aggregation before passing to the LLM:

```
                            [ User Natural Query ]
                                       │
                                       ▼
                             ┌──────────────────┐
                             │ Intent Detection │
                             └─────────┬────────┘
                                       │ Category & Entities
                                       ▼
                             ┌──────────────────┐
                             │ Context Manager  │◄── (Workspace Active Page,
                             └─────────┬────────┘     Active Symbol/Chart state)
                                       │ Enriched Context
                                       ▼
                             ┌──────────────────┐
                             │Research Retrieval│
                             └─────────┬────────┘
                                       │ Queries downstream engines
  ┌────────────────────────────────────┼──────────────────────────────────┐
  │                                    ▼                                  │
  │    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐│
  │    │  Technical   │ │ Pattern      │ │ Risk         │ │ News &       ││
  │    │  Analysis    │ │ Engine       │ │ Engine       │ │ Sentiment    ││
  │    └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘│
  │           │                │                │                │        │
  │    ┌──────▼───────┐ ┌──────▼───────┐ ┌──────▼───────┐ ┌──────▼───────┐│
  │    │ Portfolio    │ │ Backtest &   │ │ Derivatives  │ │ Decision     ││
  │    │ Engine       │ │ Strategy     │ │ Intelligence │ │ Support      ││
  │    └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘│
  └───────────┼────────────────┼────────────────┼────────────────┼────────┘
              │                │                │                │
              └────────────────┼────────────────┴────────────────┘
                               ▼ Raw Unstructured Facts
                             ┌──────────────────┐
                             │Evidence Aggregater│
                             └─────────┬────────┘
                                       │ Facts + Metadata
                                       ▼
                             ┌──────────────────┐
                             │  LLM Reasoning   │ (Specialist Analyst Role
                             └─────────┬────────┘  orchestration & safety guards)
                                       │
                                       ▼
                             ┌──────────────────┐
                             │   Explainable    │
                             │     Response     │
                             └──────────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-ai-assistant/
├── config/                          # LLM configurations
│   ├── settings.py                  # API targets, safety guard properties
│   └── prompts.py                   # System prompts for specializing roles
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App bootstrapper
│   │
│   ├── conversation/                # Sessions and context
│   │   ├── __init__.py
│   │   ├── manager.py               # Handles active user threads
│   │   └── context_manager.py       # Resolves page, symbol, and chart details
│   │
│   ├── retrieval/                   # Platform APIs interface
│   │   ├── __init__.py
│   │   ├── search_adapter.py        # Queries technical, risk, and portfolio
│   │   └── evidence_aggregator.py   # Formats facts into prompt context
│   │
│   ├── reasoning/                   # Multi-Analyst orchestrator
│   │   ├── __init__.py
│   │   ├── orchestrator.py          # Routes intents to analyst roles
│   │   └── safety_guard.py          # Enforces uncertainty warnings
│   │
│   └── explainability/              # Citation details generator
│       ├── __init__.py
│       └── citation_generator.py    # Builds references to charts and logs
│
└── tests/
    ├── test_session_manager.py
    └── test_role_routing.py
```

---

## 3. High-Level Ingestion & Lifecycle Flow

1. **Detect Intent**: Categorize user queries (e.g. Portfolio Performance vs Technical Analysis) and identify referenced entities (symbols, timeframes).
2. **Enrich Context**: ContextManager queries the workspace state (active symbol, open charts, indicators).
3. **Query Engine Adapters**: The Retrieval Engine calls TradeMind core services to fetch factual metrics.
4. **Coordinate Analyst Agent**: Route inputs to the specialist role (e.g. Risk Analyst vs Portfolio Analyst).
5. **Format & Verify citations**: Attach metadata citations linking answers back to platform evidence sources.

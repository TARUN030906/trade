# Folder Structure Guide

This guide details the structural layout of the AlphaForge AI Monorepo.

## Layout Overview

```
alphaforge-ai/
├── apps/                            # Applications
│   ├── web/                         # Next.js Frontend Portal app
│   └── api/                         # FastAPI core backend service gateway
├── services/                        # Stateless execution engines
│   ├── market-data/                 # Tick feed processor gateway
│   ├── technical-analysis/          # Technical indicators computation engine
│   ├── pattern-engine/              # Candlestick pattern detectors
│   ├── decision-engine/             # Confluence decision and aggregation layers
│   ├── news-intelligence/           # NLP and sentiment analysis service
│   ├── options-engine/              # Options pricing and chain analytics
│   ├── portfolio/                   # Portfolios index engine
│   ├── paper-trading/               # Simulated matching engine
│   ├── risk-engine/                 # Limiters and trade risk bounds
│   ├── alerts/                      # Metric threshold notification service
│   ├── backtesting/                 # Execution flow replay engine
│   ├── strategy-builder/            # Strategy design engine compiler
│   └── ai-assistant/                # Specialized LLM assistant agents
├── packages/                        # Shared runtime workspaces 
│   ├── ui/                          # Design system components
│   ├── types/                       # Shared models and Typescript types
│   ├── config/                      # Code layouts & styling configurations
│   ├── shared/                      # Validation limits and error schemes
│   └── sdk/                         # Client API integration bindings
├── infrastructure/                  # Deploy configurations
│   ├── docker/                      # Application Docker setup configurations
│   ├── nginx/                       # Ingress proxy configurations
│   ├── monitoring/                  # Prometheus scraping rules
│   └── scripts/                     # Local config tools
├── database/                        # Database schemas and schemas
│   ├── migrations/                  # Alembic db migrations
│   ├── schemas/                     # Postgres/TimescaleDB schemas
│   └── seeds/                       # Seed dataset mocks
├── docs/                            # Internal guides & walkthroughs
└── tests/                           # E2E and global integration tests
```

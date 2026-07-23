# AlphaForge AI — Core Trading Platform Monorepo

AlphaForge AI is an institutional-grade investment research, data, and execution engine framework.

## Monorepo Layout

```
alphaforge-ai/
├── apps/
│   ├── web/                         # Next.js Frontend App
│   └── api/                         # FastAPI Backend App
├── services/                        # Stateless execution engines
│   ├── market-data/                 # Tick processor connection gateway
│   ├── technical-analysis/          # Indicators calculation workers
│   ├── pattern-engine/              # Patterns detector scans
│   ├── decision-engine/             # Confluences confidence aggregators
│   ├── news-intelligence/           # NLP sentiments indexes
│   ├── options-engine/              # Options chain analytics
│   ├── portfolio/                   # Portfolios management engine
│   ├── paper-trading/               # Paper trades matching engine
│   ├── risk-engine/                 # Limiters and leverage rule guards
│   ├── alerts/                      # Screener thresholds alerts publisher
│   ├── backtesting/                 # Historic backtest runners
│   ├── strategy-builder/            # Drag-and-drop strategy composers
│   └── ai-assistant/                # RAG specialized agents
├── packages/                        # Shared packages
│   ├── ui/                          # Design system components
│   ├── types/                       # Interface definitions
│   ├── config/                      # Linting and environment profiles
│   ├── shared/                      # Code validation and error adapters
│   └── sdk/                         # Auto-generated client SDKs
├── infrastructure/                  # Deploy configurations
│   ├── docker/                      # Production Dockerfiles
│   ├── nginx/                       # Ingress proxy limits
│   └── monitoring/                  # Prometheus scraping rules
└── database/                        # Database schemas and seeds
    ├── migrations/                  # Alembic db migrations
    ├── schemas/                     # Postgres/Timescale schemas
    └── seeds/                       # Seed dataset mocks
```

## Running the Development Environment

Launch all databases and scaffolding applications:
```bash
docker compose up --build
```

Review endpoints:
- Ingress Portal: `http://localhost:3000`
- REST Gateway: `http://localhost:8000/health`

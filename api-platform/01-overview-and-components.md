# API Platform & Gateway — Overview & Components

> Production-grade API Platform serving as the single entry point. Decouples clients from internal services using a central gateway, routing requests to REST, WebSockets, or streaming adapters.

---

## 1. Gateway & Router Architecture

The API Platform encapsulates all internal engine microservices from the public network, serving client applications, CLI systems, and third-party integrations:

```
  [ Web Frontend ]  [ Desktop Client ]  [ CLI SDKs ]  [ 3rd-Party Integrations ]
         │                 │                 │                    │
         └─────────────────┼─────────────────┴────────────────────┘
                           ▼ Public Network ingress
                ┌─────────────────────────────┐
                │         API Gateway         │ (JWT validation, SSL termination,
                │   (Reverse Proxy / Nginx)   │  Rate limiting, Request validation)
                └──────────────┬──────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐ Shared contracts matching
         ▼                     ▼                     ▼
  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
  │   REST API   │      │  WebSocket   │      │  Streaming   │
  │    Router    │      │   Gateway    │      │ API Adapter  │
  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘
         │                     │                     │
         └─────────────────────┼─────────────────────┘ internal gRPC / PubSub
                               ▼
                        ┌──────────────┐
                        │Internal Route│
                        │  Dispatcher  │
                        └──────┬───────┘
                               │ Private Network Routing
         ┌───────────────┬─────┴─────────┬───────────────┐
         ▼               ▼               ▼               ▼
  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
  │ Market Data │ │  Portfolio  │ │ Risk Engine │ │ AI Research │
  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-api-platform/
├── config/                          # Gateway configurations
│   ├── settings.py                  # API limits, SSL properties keys
│   └── routes.json                  # Gateway proxy target matches
│
├── registry/                        # API Contract Registry
│   ├── schemas/                     # Shared JSON/Protobuf schemas
│   │   ├── market.json
│   │   └── portfolio.json
│   └── openapi.yaml                 # Auto-generated OpenAPI specs
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # Gateway runner
│   │
│   ├── gateway/                     # Proxy and rate limiters
│   │   ├── __init__.py
│   │   ├── limiter.py               # Redis rate-limiting rules
│   │   └── validator.py             # Schema validator pipelines
│   │
│   ├── rest/                        # REST endpoint controllers
│   │   ├── __init__.py
│   │   └── router.py                # REST endpoints mappings
│   │
│   ├── websocket/                   # WS tunnels
│   │   ├── __init__.py
│   │   └── connection_manager.py    # WS group-connection lists
│   │
│   └── webhooks/                    # Future delivery system
│       ├── __init__.py
│       └── webhooks_engine.py       # Event publishers outbound
│
└── tests/
    ├── test_gateway_routing.py
    └── test_schemas_validation.py
```

---

## 3. High-Level Ingestion & Lifecycle Flow

1. **Verify Ingress Request**: Verify the request with JWT signature checks, route keys validation, and rate limiters verification.
2. **Translate Scheme Contracts**: The Schema Validator compares request payloads against the database schema registry.
3. **Route Service Target**: Forward validated requests to internal engines (e.g. Portfolio, Risk) using private network connections.
4. **Transform Output Values**: Downstream JSON responses are formatted and verified before returning to client connections.

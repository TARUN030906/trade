# API Platform & Gateway — Contract Registry & SDKs

> OpenAPI Schema Registry configurations, auto-generated SDK pipelines, and SDK runtime implementations.

---

## 1. API Contract Registry

To prevent API drift and schema discrepancies across frontends, SDKs, and backend services, the platform uses an **API Contract Registry**. This registry defines standard schemas for all data models:

```
                            [ API Schema Definitions ]
                                  (YAML / JSON)
                                         │
                                         ▼
                            ┌────────────────────────┐
                            │ OpenAPI Schema Registry│
                            └────────────┬───────────┘
                                         │
         ┌───────────────────────────────┼───────────────────────────────┐
         ▼                               ▼                               ▼
  ┌──────────────┐                ┌──────────────┐                ┌──────────────┐
  │   Gateway    │                │ SDK Generator│                │  Developer   │
  │  Validation  │                │(TS/Python/etc)│                │    Portal    │
  └──────────────┘                └──────────────┘                └──────────────┘
```

- **Unified Schema Registry**: Raw protocol and interface JSON files are version-controlled in the target directory `/registry/schemas/`.
- **Validation Pipeline**: Downstream engines use the registry files to validate incoming payloads, identifying missing or malformed fields before routing.

---

## 2. Multi-Language SDK Generator

The platform generates custom client SDKs directly from the unified repository schemas:

- **Python SDK**: Automatically builds typed models, HTTP retry logic, and uvloop WebSocket collectors.
- **TypeScript / JS SDK**: Generates typed fetch declarations and WebSocket event emitters.
- **CLI Utilities**: Compiles cmd properties parser mappings.

---

## 3. SDK Client Definition Interfaces

Auto-generated libraries implement standard integration properties definitions:

```typescript
import { TradeMindClient } from '@trademind/sdk-ts';

const client = new TradeMindClient({
  apiKey: 'tm_api_key_89023423948',
  environment: 'production',
  enableRetries: true,
  maxRetryAttempts: 3
});

// Access typed API methods
const portfolio = await client.portfolio.getSummary("port_demo_01");
console.log(portfolio.net_return_pct);

// Subscribe to streaming ticks
client.market.subscribeTicker('RELIANCE', (tick) => {
  console.log(`LTP: ${tick.ltp}`);
});
```
---

## 4. Schema Evolution Rules

Modifications to the registry schemas must follow backward compatibility constraints:
- Adding optional fields is permitted.
- Modifying parameters type assignments or removing existing fields requires deploying a new major version route (e.g. `/api/v2/...`).

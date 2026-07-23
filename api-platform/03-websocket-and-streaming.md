# API Platform & Gateway — WebSocket & Streaming APIs

> WebSocket gateway connections manager, subscription routing channels, and Server-Sent Events (SSE) models.

---

## 1. WebSocket Gateway (Duplex Channels)

The `WebSocketGateway` maintains stateful, low-latency connections to client interfaces, managing message dispatching and connection health:

- **Connection Authentication**: Credentials (JWT session token) must be passed as custom ticket query parameters during the initial handshake.
- **Heartbeat Protocol**: Clients send ping frames every 30 seconds; the gateway responds with pong frames. Connections are closed if a client fails to send a ping within 60 seconds.
- **Connection Registry**: Tracks active connections in Redis, grouping them by user interests to support targeted message broadcasting.

```
       [ Client Connection ] ──► (Initiates WebSocket Handshake)
                 │
                 ▼
       [ Handshake Validator ] ──► (Verifies JWT Ticket Query Parameter)
                 │
                 ▼
       ┌───────────────────────────────┐
       │   Redis Connection Registry   │
       │  (Groups active connections)  │
       └──────────────┬────────────────┘
                      ▼
       [ Route Message Event ] ──► (Dispatches to Subscriber Channel)
```

---

## 2. Low-Overhead Server-Sent Events (SSE)

For read-only data streams (e.g. news updates or backtest analytics progress curves), the gateway uses Server-Sent Events (SSE) to reduce connection overhead compared to full WebSockets:

- **SSE Channels Registry**:
  - `/api/v1/stream/news`: Real-time news sentiment logs.
  - `/api/v1/stream/backtest/{backtest_id}`: Rolling execution progress telemetry.
  - `/api/v1/stream/alerts`: Live screener matches and risk events.

---

## 3. Subscription Management Payload

Clients manage active data feeds by sending subscription payloads to active WebSocket tunnels:

```json
{
  "action": "subscribe",
  "channels": [
    "market:ticker:NIFTY",
    "portfolio:pnl:usr_78912",
    "screener:alerts:high"
  ]
}
```
---

## 4. Scalability Optimization

To support high-concurrency streaming, the WebSocket gateway offloads heavy tasks (e.g., parsing raw market ticks) to worker instances. The gateway only handles connection state and message delivery, pulling serialized payloads directly from Redis Pub/Sub channels to write to clients.

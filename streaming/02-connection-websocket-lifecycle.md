# Market Streaming Engine — Connection & WebSocket Lifecycle

> Detailed architecture for connection management, authentication, heartbeat monitoring, auto-reconnection, and subscription handling.

---

## 1. Connection Pool & Allocation

To handle high volumes of instruments without hitches, the stream collector splits subscriptions across multiple WebSockets (WebSocket Connection Pool).

```
                 ┌────────────────────────────────┐
                 │       ConnectionManager        │
                 └──────────────┬─────────────────┘
                                │ Allocates
         ┌──────────────────────┼──────────────────────┐
         ▼                      ▼                      ▼
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│WebSocketClient 1 │   │WebSocketClient 2 │   │WebSocketClient N │
│ (Index & Fut)    │   │ (Options CE)     │   │ (Options PE)     │
└──────────────────┘   └──────────────────┘   └──────────────────┘
```

### Connection Limits & Rules
- **Instruments per Connection**: Maximum 300 symbols per WebSocket connection (to prevent packet congestion and buffer overflow).
- **Dynamic Allocation**: Real-time division. As a user adds symbols to their watchlist, the `SubscriptionManager` decides which WebSocket client receives the subscribe request.
- **Connection Threading**: Each WebSocket reader runs in its own task on the `uvloop` event loop, communicating with the main thread via asynchronous lock-free queues.

---

## 2. Authentication Lifecycle

The `AuthenticationManager` fetches, caches, and rotates credentials to authenticate with the market data provider.

```mermaid
sequenceDiagram
    participant Auth as AuthenticationManager
    participant DB as Postgres (Core)
    participant Redis as Redis (DB 1)
    participant Provider as Provider Auth API

    Auth->>Redis: Check current Access Token
    alt Token Exists & Valid
        Redis-->>Auth: Return Access Token
    else Token Expired / Missing
        Auth->>DB: Fetch API Key & API Secret
        DB-->>Auth: Return Credentials
        Auth->>Provider: Request Session Token (POST /login)
        Provider-->>Auth: Return Session Token & Expiry
        Auth->>Auth: Compute Access Token (SHA256 signature)
        Auth->>Redis: Store Access Token (TTL = Token Expiry)
    end
    Note over Auth: Inject Token into WebSocket connection header
```

---

## 3. WS Lifecycle, Heartbeat & Latency Monitor

```mermaid
stateDiagram-v2
    [*] --> DISCONNECTED
    DISCONNECTED --> CONNECTING : Connect Triggered
    CONNECTING --> AUTHENTICATING : TCP Est & Handshake
    AUTHENTICATING --> CONNECTED : Auth OK (Welcome Msg)
    AUTHENTICATING --> DISCONNECTED : Auth Fail / Error
    
    state CONNECTED {
        [*] --> IDLE
        IDLE --> SEND_PING : Ping Interval (10s)
        SEND_PING --> WAIT_PONG
        WAIT_PONG --> IDLE : Pong Recv (Reset Missed count)
        WAIT_PONG --> MISSING_HEARTBEAT : Timeout (5s)
        MISSING_HEARTBEAT --> DISCONNECTING : Missed Count >= 3
    }
    
    CONNECTED --> DISCONNECTED : Conn Close / Network Error
    DISCONNECTING --> DISCONNECTED : Close Handshake
    DISCONNECTED --> RECONNECTING : Auto-Reconnect Triggered
    RECONNECTING --> CONNECTING : Next Attempt (Backoff)
```

### Heartbeat Manager (`HeartbeatManager`)
- **Ping Interval**: Send ping every 10 seconds.
- **Pong Timeout**: Expect pong reply within 5 seconds.
- **Missed Pongs**: If three consecutive pongs are missed, flag the connection as unhealthy and force-terminate the socket to trigger reconnection.
- **Latency Monitor**: Record the time delta between ping send and pong receive. Export this value to `latency_tracker` as `network_latency_ms`.

---

## 4. Reconnection & Subscription Recovery

If the socket disconnects, the system must recover gracefully without dropping subscriptions.

### Auto Reconnection flow (`ReconnectionManager`)
1. **Network Interrupt**: Detect socket closed or heartbeat fail.
2. **Transition state**: Mark client status as `RECONNECTING` (inhibit event dispatch loop to avoid downstream warnings).
3. **Exponential Backoff**:
   - Initial wait: `1.0` second.
   - Growth factor: `2.0`x (e.g. 1s → 2s → 4s → 8s → 16s → 32s).
   - Maximum Jittered delay: `60.0` seconds max.
   - Random jitter: $\pm 10\%$ query spread to prevent "thundering herd" load on the provider.
4. **Acquire Token**: Re-authenticate via `AuthenticationManager`.
5. **Subscription Recovery**:
   - Query `SubscriptionManager` for the list of active symbols registered to this socket ID prior to disconnect.
   - Batch symbols into multi-subscribe messages (max 100 symbols per request packet).
   - Verify subscription confirmations from server.
   - Resume message parsing and reset fail counts.

---

## 5. Network Exception & Packet Handling

### 5.1 Out-of-order & Duplicate Ticks
- **Sequence Audit**: Every tick package contains an exchange sequence number or timestamp.
- **Deduplication Filter**: The processor checks incoming sequence values against an in-memory ring-buffer containing the last 10,000 processed sequence numbers for that instrument. Duplicate matches are discarded instantly.
- **Out-of-order check**: If tick sequence is smaller than the last processed sequence for that instrument, the tick is sent to the Out-of-Order processor to be evaluated (historical ticks are stored in database but do not update the live cache).

### 5.2 Dropped Packet Detection
- **Gap analysis**: If sequencing jumps (e.g., $101 \rightarrow 103$), log a packet-drop warning.
- **Recovery action**: If gaps persist (> 5 missing sequence steps), trigger a request through the Provider REST client to fetch snapshot bars to repair the historical aggregate gap.

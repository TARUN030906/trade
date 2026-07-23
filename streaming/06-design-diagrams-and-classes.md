# Market Streaming Engine — Design Diagrams & Classes

> Engineering blueprints detailing core classes, operational interface methods, and runtime execution sequences.

---

## 1. Class Diagram

```mermaid
classDiagram
    class BaseAdapter {
        <<abstract>>
        +String api_key
        +String access_token
        +connect()*
        +subscribe(List~int~ tokens)*
        +unsubscribe(List~int~ tokens)*
        +disconnect()*
    }

    class KiteAdapter {
        +KiteTicker ticker
        +connect()
        +subscribe(List~int~ tokens)
        +unsubscribe(List~int~ tokens)
        +on_ticks(ticks)
        +on_connect()
        +on_close()
    }

    class ConnectionManager {
        +dict socket_pool
        +SubscriptionManager sub_mgr
        +AuthManager auth_mgr
        +init_pool()
        +distribute_tokens(List~int~ tokens)
        +monitor_pool_health()
    }

    class SubscriptionManager {
        +set active_tokens
        +dict token_to_socket_map
        +add_subscription(int token)
        +remove_subscription(int token)
        +get_allocated_socket(int token)
    }

    class DataValidator {
        +validate_tick(NormalizedTick tick) bool
        +is_market_open() bool
    }

    class DataNormalizer {
        +normalize_packet(raw_data) NormalizedTick
    }

    class TimeframeAggregator {
        +dict ohlc_states
        +aggregate_tick(NormalizedTick tick)
        +flush_bucket(String timeframe)
    }

    class DataPersistenceManager {
        +List batch_buffer
        +int max_batch_size
        +float flush_interval
        +write_tick(NormalizedTick tick)
        +write_ohlc(OhlcBar bar)
        +flush_to_db()
    }

    BaseAdapter <|-- KiteAdapter
    ConnectionManager *--> BaseAdapter
    ConnectionManager *--> SubscriptionManager
    KiteAdapter ..> DataNormalizer : calls
    DataNormalizer ..> DataValidator : inputs to
    DataValidator ..> TimeframeAggregator : feeds valid ticks
    TimeframeAggregator *--> DataPersistenceManager
```

---

## 2. Startup & Connection Handshake Sequence

```mermaid
sequenceDiagram
    participant App as Main Application
    participant Auth as AuthManager
    participant Pool as ConnectionManager
    participant WS as WebSocketClient
    participant Provider as Exchange API

    App->>Auth: Obtain Access Credentials
    Auth->>Auth: Check / Refresh Token
    Auth-->>App: Credentials Ready
    App->>Pool: Initialize Socket Pool
    Pool->>Pool: Calculate Allocations
    Pool->>WS: Create Socket Client Instance
    WS->>Provider: Initiate TCP Handshake (wss://...)
    Provider-->>WS: Connection Established
    WS->>WS: Start Heartbeat Monitor
    WS->>Provider: Authenticate Packet (Token + Signature)
    Provider-->>WS: Authentication Acknowledged (Welcome)
    Pool->>WS: Subscribe Active Watchlist
    WS->>Provider: Subscribe List (Tokens: 1001, 1002...)
    Provider-->>WS: Streams Raw Ticks
```

---

## 3. Real-Time Tick Processing Pipeline

Sequence map of a single tick moving from ingestion to target consumers.

```mermaid
sequenceDiagram
    participant Provider as Exchange WS Feed
    participant WS as WebSocketClient
    participant Normalizer as DataNormalizer
    participant Validator as DataValidator
    participant Dispatcher as EventDispatcher
    participant Aggregator as TimeframeAggregator
    participant Persist as DataPersistenceManager
    
    Provider->>WS: Raw byte frame
    activate WS
    WS->>Normalizer: Convert raw JSON/Bytes
    deactivate WS
    activate Normalizer
    Normalizer-->>Normalizer: Extract symbol & fields
    Normalizer->>Validator: Standard NormalizedTick
    deactivate Normalizer
    activate Validator
    Validator-->>Validator: Run Integrity Checks (Price, Time)
    alt Tick Invalid
        Validator->>Validator: Write to Dead Letter Log
    else Tick Valid
        Validator->>Dispatcher: Publish valid tick
        activate Dispatcher
        Dispatcher-->>Dispatcher: Publish to Redis `tick:{symbol}`
        deactivate Dispatcher
        
        Validator->>Aggregator: Process tick
        activate Aggregator
        Aggregator-->>Aggregator: Update in-memory rolling OHLC
        Aggregator->>Persist: Push tick details
        deactivate Aggregator
        
        activate Persist
        Persist-->>Persist: Update Redis quote cache
        Persist-->>Persist: Add to binary COPY buffer
        alt Buffer reaches size OR 50ms pulse
            Persist-->>Persist: Execute PostgreSQL binary COPY
        end
        deactivate Persist
    end
    deactivate Validator
```

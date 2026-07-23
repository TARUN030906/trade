# API Platform & Gateway — Adapters & Webhooks

> Outbound Webhook dispatching pipelines, cryptographical signature generation, and broker adapter interfaces.

---

## 1. Outbound Webhook Dispatching Pipeline

To support external integrations, the `WebhookManager` publishes system notifications to registered user URLs (e.g. notifying third-party endpoints when a backtest completes or an alert triggers):

```
       [ Internal Event: BacktestCompleted ] ──► (Triggered by Event Bus)
                         │
                         ▼
       [ Resolve Subscribed Webhook Webheads ]
                         │
                         ▼
       ┌───────────────────────────────────┐
       │     Webhook Signing Generator     │
       │ (Attaches Cryptographic Signature)│
       └─────────────────┬─────────────────┘
                         ▼
       [ Send Outbound HTTP POST Request ] ──► (Dispatches to user webhook URL)
                         │
      ┌──────────────────┴──────────────────┐
      ▼ (Status != 200 OK?)                 ▼ (Status == 200 OK?)
 [ Trigger Retries Engine ]           [ Log Success delivery record ]
  - Exponential backoff                - Clean queues items
  - Re-queues task
```

---

## 2. Webhook Event Selection & Payload

Users configure webhooks in the Developer Portal, selecting categories like `BacktestCompleted`, `PortfolioChanged`, or `AlertTriggered`.

### Payload Format (e.g. AlertTriggered)
```json
{
  "event": "alert.triggered",
  "timestamp": 1784380800,
  "payload": {
    "alert_id": "alt_90234-92384",
    "symbol": "RELIANCE",
    "alert_type": "PRICE_BREAKOUT",
    "alert_quality_score": 0.88
  }
}
```

---

## 3. Cryptographic Signature Generation

Every webhook payload includes an `X-TradeMind-Signature` request header, allowing receivers to verify payload integrity and origin:

$$\text{Signature} = \text{HMAC-SHA256}(\text{SecretKey}, \text{Timestamp} + "." + \text{RawJsonPayload})$$

Where `SecretKey` is a unique signing secret provided to the user upon registering their webhook target.

---

## 4. Integration Service Adapters

To communicate with third-party providers (brokers, market data feeds, or payment processors), the integration layer defines standardized adapter interfaces:
- **Broker Interface**: Methods for placing margin orders, matching trades, and query portfolio summaries.
- **Feed Interface**: Methods for subscribing to real-time option logs and fetching historical tick bars.

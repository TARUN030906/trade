# Financial News Intelligence Engine — Caching & Telemetry

> Redis DB 5 caching models, broker queue integrations, and operational Prometheus monitoring configurations.

---

## 1. In-Memory Event Cache Layer (Redis DB 5)

To support rapid similarity looks and event consolidation, the engine uses **Redis DB 5 (News & Events Storage)**.

```
[ New Article ] ──► Check similarity with active Event Centroids (Redis DB 5)
                            │
                            ▼
              Associate or Create Canonical Event
                            │
                            ▼
              Write updated event state back to Redis
```

- **Key Schema**: `news:event:{event_id}`
- **Storage Type**: Redis Hash (`HSET`) or JSON objects mapping canonical event parameters.
- **TTL Cache Policies**:
  - Live developing stories: TTL 48 Hours.
  - Completed archive indices: TTL 7 Days.
- **Centroid Vector storage**: High-speed database memory caches index active centroid vectors (e.g. using RedisHNSW vectors indexes) to execute fast cosine similarity checks on incoming article embeddings.

---

## 2. Event Bus Routing Channels

- **Raw Ingestion Channels**: `news:raw`
  - Ingestion daemons publish crawled raw articles onto this channel.
- **Structured News Output Channel**: `news:events`
  - The finalized event payloads are published here. The Decision Support Engine and AI Alert service subscribe to this channel directly.

---

## 3. Operational Monitoring Gauges

Exposes performance metrics on port `8004`:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `news_articles_collected` | Counter | `provider_name` | Total raw articles crawled |
| `news_processing_latency_ms` | Histogram | `pipeline_phase` | Latency breakdown across deduplication, clustering, and NLP |
| `news_duplicate_rate_pct` | Gauge | `node_id` | Ratio of duplicate article evictions |
| `news_sentiment_distribution`| Counter | `polarity` | Count of positive/negative classifications |
| `news_api_failures` | Counter | `provider_name, status_code` | Connection exceptions from news providers |
| `news_queue_backlog` | Gauge | `queue_priority` | Raw articles waiting in normalizer queue |

- **Liveness probe**: `GET /health/liveness` returns `200 OK` while primary worker threads run.
- **Readiness probe**: `GET /health/readiness` returns `200 OK` once connection pools to Redis DB 5 and the PostgreSQL database are verified.

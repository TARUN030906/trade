# AI Research Assistant — Integration & Telemetry

> Event bus pipelines, Redis DB 14 session/conversations cache layouts, and Prometheus monitoring parameters.

---

## 1. Event Bus Integrations

The `AIAssistant` engine subscribes to multiple platform streams to enrich its context:

- **Incoming Subscriptions**:
  - `portfolio:updates`: Real-time updates to NAV, cash balances, and positions.
  - `risk:updates`: Real-time updates to VaR, drawdowns, and risk flags.
  - `backtest:completed`: Details and results of completed backtests.
  - `analysis:technical`: Indicators, breakouts, and trends data.
  - `news:intelligence`: News articles and sentiment scores.
- **Outgoing Publications**:
  - `assistant:summaries`: Publishes generated daily or weekly summaries.
  - `assistant:telemetry:usage`: Publishes metrics tracking conversational usage and citation counts.

---

## 2. In-Memory Active Cache Layout (Redis DB 14)

Conversational states and session contexts are cached in **Redis DB 14 (AI Agent Memory Cache)**:

- **Session Context Hash**: `assistant:session:{session_id}`
  - Fields: `user_id`, `active_symbol`, `active_timeframe`, `active_page`, `last_interaction_time`.
- **Conversation History List**: `assistant:history:{session_id}`
  - Cap-limited list (`LTRIM` at 20 items) containing recent user queries and assistant responses for conversation context.
- **Temporary Workspace Cache**: `assistant:ref:charts:{session_id}`
  - Set of chart IDs, indicators, and symbols referenced in the current session.

---

## 3. Telemetry Monitoring Metrics

Metrics are exposed on port `8014` for Prometheus scraping:

### Prometheus Metric Definitions

| Metric Name | Type | Labels | Description |
|---|---|---|---|
| `assistant_response_latency_ms` | Histogram | `role` | Total latency to generate assistant responses |
| `assistant_retrieval_latency_ms` | Histogram | `engine` | Search time to fetch data from engine adapters |
| `assistant_context_size_tokens` | Histogram | `role` | Input token count of the prompt context window |
| `assistant_citation_coverage_pct` | Gauge | `role` | Percentage of responses containing valid engine citations |
| `assistant_errors_total` | Counter | `role, error_type`| Total runtime errors logged during response generation |
| `assistant_cpu_utilization` | Gauge | `node_id` | CPU usage of assistant engine processes |
| `assistant_memory_rss_bytes` | Gauge | `node_id` | Memory usage of assistant engine processes |

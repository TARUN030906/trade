# API Platform & Gateway — REST API Design

> REST endpoints routing standards, payload envelope schemas, and API versioning rules.

---

## 1. REST Response Envelope Standards

All REST API endpoints use a standardized JSON wrapper to ensure predictable parsing in frontend, CLI, and SDK components:

### 1.1 Success Response Envelope
```json
{
  "status": "success",
  "data": {
    "symbol": "RELIANCE",
    "ltp": 2450.00
  },
  "timestamp": "2026-07-18T16:00:00Z"
}
```

### 1.2 Error Response Envelope
```json
{
  "status": "error",
  "error": {
    "code": "AUTHENTICATION_FAILED",
    "message": "The provided authorization credentials are invalid or expired",
    "details": {
      "reason": "Token expired at 2026-07-18T15:45:00Z"
    }
  },
  "timestamp": "2026-07-18T16:01:00Z"
}
```

---

## 2. Query Parameters Standards

- **Pagination**: Zero-indexed page limits:
  `GET /api/v1/backtests?page=0&size=20`
- **Filtering**: Keys comparison routing:
  `GET /api/v1/strategies?filter[status]=ACTIVE`
- **Sorting**: Multi-column ordering:
  `GET /api/v1/alerts?sort=-timestamp,priority`
- **Idempotency**: Bulk mutations (such as posting mock trades orders) support an `X-Idempotency-Key` header to prevent double execution.

---

## 3. Semantic Versioning & Deprecation

The API platform implements structural versioning parameters to manage path expansions:

- **URI Versioning**: Major versions are specified directly in the routing path:
  `/api/v1/portfolio`
- **Deprecation Policy**:
  - Deprecated endpoints return a `Warning: 299 - "Endpoint deprecated. Scheduled for removal on YYYY-MM-DD"` HTTP response header.
  - The Schema Registry schedules version removals matching TradeMind's release policy.

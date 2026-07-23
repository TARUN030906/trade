# Security, Privacy, Compliance, & Governance Platform — Encryption & Secrets

> Cryptographic mechanisms, data-at-rest encryption configurations, and secrets manager integrations.

---

## 1. Cryptographic Standards (Transit & Rest)

TradeMind AI enforces encryption standards across all computational layers to prevent data leaks:

- **Data in Transit (TLS 1.3)**:
  - All public HTTPS and WebSocket traffic must use **TLS 1.3** (with TLS 1.2 as a fallback, disabling vulnerable cipher suites).
  - Internal service-to-service gRPC communication must use Mutual TLS (**mTLS**) to encrypt data and authenticate services.
- **Data at Rest (AES-256)**:
  - Database tables storing sensitive data (e.g., user profiles) are encrypted at rest using **AES-256-GCM**.
  - Backups are encrypted during execution before transfer to secondary storage networks.

---

## 2. Secrets Management Integration

The platform manages database credentials, APIs keys, and encryption certificates using a secure external vault (e.g. **HashiCorp Vault** or **AWS Secrets Manager**):

```
       [ Private Vault Cluster ] (Stores API Keys, DB Creds, JWT Keys)
                 │
                 ▼
       [ Vault Access Adapter ] (Authenticates via AppRole identity credentials)
                 │
                 ▼
       ┌───────────────────────────────┐
       │   Cached Secrets Registry     │
       │ (Caches credentials in memory)│
       └──────────────┬────────────────┘
                      ▼
       [ In-Memory Injection ] ──► (Injected into active microservice environments)
```

- **AppRole Authentication**: Microservices authenticate with the Vault cluster using unique AppRole credentials. These credentials are rotated to limit access windows.
- **No Disk Persistence**: Credentials and API keys are stored in-memory. They are never written to disk, configuration files, or logs.

---

## 3. Dynamic Key Rotation Policies

- **Encryption Keys Rotation**: Data encryption keys are rotated automatically every 90 days.
- **JWT Key Rotation**: The signing keys for JWT access tokens are rotated every 30 days. Old keys are maintained for a 24-hour grace period to validate active sessions.
- **Token Expiries**: Session access tokens are set to short lifetimes (15 minutes). Users must present a valid refresh token to extend their session.

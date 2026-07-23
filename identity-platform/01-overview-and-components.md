# Identity & Workspace Platform — Overview & Components

> Decoupled user management and RBAC access permissions platform. Translates identities into workspace environments while isolating resources across tenants.

---

## 1. Layered Identity & Resources Model

To scale from individual retail traders to enterprise desks, the platform decouples the actual user identity from the organizations they belong to and the workspaces they access:

```
                            [ User Action Login ]
                                      │
                                      ▼
                            ┌───────────────────┐
                            │  Identity Service │ (Credentials, OAuth)
                            └─────────┬─────────┘
                                      │ Identity UUID
                                      ▼
                            ┌───────────────────┐
                            │Organization Service│ (Sub-Tenant boundaries)
                            └─────────┬─────────┘
                                      │ Member Groups
                                      ▼
                            ┌───────────────────┐
                            │ Workspace Manager │ (Isolated Workspaces)
                            └─────────┬─────────┘
                                      │ Permissions Target
                                      ▼
                            ┌───────────────────┐
                            │  Resources Layer  │
                            └─────────┬─────────┘
                                      │
       ┌──────────────┬───────────────┼───────────────┬──────────────┬──────────────┐
       ▼              ▼               ▼               ▼              ▼              ▼
  ┌────────┐     ┌────────┐      ┌────────┐      ┌────────┐     ┌────────┐     ┌────────┐
  │ Charts │     │Strat's │      │Reports │      │ Alerts │     │Dashbrds│     │PaperAcc│
  └────────┘     └────────┘      └────────┘      └────────┘     └────────┘     └────────┘
       │              │               │               │              │              │
       ├──────────────┴───────────────┼───────────────┴──────────────┼──────────────┘
       ▼                              ▼                              ▼
  ┌────────┐                     ┌────────┐                     ┌────────┐
  │Backtest│                     │Layouts │                     │ AI Conv│
  └────────┘                     └────────┘                     └────────┘
```

---

## 2. Directory & Domain Project Structure

```
trademind-identity-platform/
├── config/                          # Security configurations
│   ├── settings.py                  # Token expiries, OAuth redirect URIs
│   └── permissions_matrix.json      # Mapping of roles to claims
│
├── src/
│   ├── __init__.py
│   ├── app.py                       # App loader
│   │
│   ├── identity/                    # Authentication engines
│   │   ├── __init__.py
│   │   ├── auth_service.py          # Email/Password + OAuth flow handler
│   │   └── recovery.py              # Password reset and recovery flow
│   │
│   ├── sessions/                    # Active session tracking
│   │   ├── __init__.py
│   │   └── session_manager.py       # Session lifecycle and tokens revocation
│   │
│   ├── authorization/               # RBAC Permissions validator
│   │   ├── __init__.py
│   │   └── rbac.py                  # Validates roles and permissions rules
│   │
│   └── workspace/                   # Workspace and Organization managers
│       ├── __init__.py
│       ├── organization.py          # Handles cross-tenant boundaries
│       └── workspace_service.py     # Workspace resource allocations
│
└── tests/
    ├── test_rbac.py
    └── test_token_lifecycle.py
```

---

## 3. High-Level Authenticated Flow

1. **Authentication request**: User logs in via credentials or OAuth; the Identity Service validates the request and issues a signed JWT token.
2. **Session initialization**: The Session Manager registers the active connection in the database, setting expiry thresholds.
3. **Authorization Check**: Accessing a resource (e.g. updating a strategy) triggers an RBAC lookup against the active workspace definition to verify permission claims.
4. **Isolate workspaces**: The Workspace Service partitions the request, ensuring actions are bound strictly to the active user's environment or their shared organization.

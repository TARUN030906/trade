# Identity & Workspace Platform — Authorization & RBAC

> Role-Based Access Control (RBAC) structures definitions, permissions schemas mapping, and validation rules.

---

## 1. Role-Based Access Control (RBAC) Hierarchy

The platform implements a Role-Based Access Control (RBAC) model to authorize actions based on the user's role in the active workspace or organization:

```
                            [ User Request API Action ]
                                         │
                                         ▼
                            [ Ingest Session JWT claims ]
                                         │
                                         ▼
                            [ Match Active Workspace ID ]
                                         │
                                         ▼
                            [ Verify Permission Claims ]
                                         │
       ┌─────────────────────────────────┴─────────────────────────────────┐
       ▼ (Contains permission?)                                            ▼ (Missing permission?)
  [ Grant Action Access ]                                            [ Raise 403 Forbidden ]
```

---

## 2. Roles and Permissions Matrix

The default role configurations determine layout and operation accessibility:

| Role | Target Space | Description | Allowed Actions |
|---|---|---|---|
| **Viewer** | Workspace | Read-only access | `View Dashboard`, `View Portfolio`, `Export Reports` |
| **Trader (Paper)**| Workspace | Active simulation trading | `Viewer` + `Create Order (Paper)`, `Manage Alerts` |
| **Researcher** | Workspace | Custom testing and analysis | `Trader` + `Create Strategy`, `Delete Strategy`, `Run Backtest` |
| **Workspace Admin**| Workspace | Manage room properties | `Researcher` + `Edit Dashboard`, `Delete Workspace` |
| **Org Admin** | Organization | Manage team members | `Workspace Admin` + `Invite Members`, `Manage Organization` |
| **Platform Admin**| System | Global operators limits | `All Actions` + `Sysadmin dashboard control` |

---

## 3. JWT Claims Structure

Permissions are encoded directly into the user's session JWT token as audience claims to enable fast, stateless authorization checks:

```json
{
  "sub": "usr_78912-32948",
  "org_id": "org_alphas_01",
  "workspace_id": "work_desk_04",
  "role": "RESEARCHER",
  "permissions": [
    "view:dashboard",
    "create:strategy",
    "run:backtest",
    "manage:alerts"
  ],
  "exp": 1784380800
}
```
---

## 4. Fine-Grained Dynamic Checks

For resource-specific actions (e.g. editing a custom strategy), the authorization engine performs double verification:
1. **Scope Check**: Verifies the JWT contains the required permission (e.g., `edit:strategy`).
2. **Ownership Check**: Verifies the user or their active organization owns the resource (e.g. `strategy.owner == user.id || strategy.org_id == user.org_id`).

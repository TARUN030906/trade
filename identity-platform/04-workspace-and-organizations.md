# Identity & Workspace Platform — Workspace & Organizations

> Workspace allocations structures, Organization member teams, and security isolation layers.

---

## 1. Workspace Isolation & Storage

The `WorkspaceManager` partitions user resources (such as watchlists, strategies, backtests, and AI conversations) into isolated logical workspace containers. Users can maintain multiple workspaces (e.g., "Intraday Desk" and "Options Research Room") and switch between them seamlessly.

### Workspace Document Structure
Each workspace is defined by a layout and assets configuration payload:
```json
{
  "workspace_id": "work_desk_04",
  "owner_id": "usr_78912-32948",
  "org_id": "org_alphas_01",
  "title": "Options Research Room",
  "assets": {
    "watchlists_ids": ["wt_01", "wt_02"],
    "strategies_ids": ["strat_9023", "strat_9801"],
    "dashboard_layout": "layout_options_grid.json"
  },
  "preferences": {
    "timezone": "UTC",
    "theme": "DARK",
    "language": "en"
  }
}
```

---

## 2. Organization Boundaries & Sharing

To support institutional team environments:
- **Organization Creation**: Users can create organizations to group accounts under a shared billing and resource space.
- **Workspace Sharing**: Members can share workspace configurations, custom strategies, and research reports within their organization.
- **Invitations Manager**: Allows organization owners to send secure invitation link tokens to add team members with predefined roles (e.g., Reader, Researcher).

```
                      [ Organization: Alpha Capital ]
                         │                       │
         ┌───────────────┴───────────────┐       └─────────────────────┐
         ▼                               ▼                             ▼
  [ Workspace A ]                 [ Workspace B ]               [ Team Member ]
   - Strategies (private)          - Charts (shared)             - Role: Researcher
   - Dashboards (private)          - Reports (shared)            - Org: Alpha Capital
```

---

## 3. Cross-Tenant Isolation

To guarantee database security and prevent unauthorized access:
- **Row-Level Security (RLS)**: Enforces table filtering on `org_id` and `workspace_id` columns in PostgreSQL.
- **Caching Isolation**: Isolates Redis caches using partitioned prefixes (e.g., `org:{org_id}:workspace:{workspace_id}:{resource}`).

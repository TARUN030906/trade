# Identity & Workspace Platform — Event-Driven Security

> Domain Event publishing mappings, Audit logging triggers, and logs structure logs.

---

## 1. Domain Event Mappings

To decouple authentication activity from downstream consumers (e.g. sending emails, updating billing, logging audits), the platform publishes **Domain Security Events** to the Event Bus:

```
    [ User Registration Action ]
                 │
                 ▼
        [ Identity Service ] ──► (Publishes UserRegistered Event)
                 │
  ┌──────────────┼──────────────┬──────────────┬──────────────┐
  ▼              ▼              ▼              ▼              ▼
[Notify Eng]  [Audit Log]  [Billing Sys]  [AI Personal]  [Analytics]
  (Welcome      (Writes       (Registers      (Creates       (Metrics
   email)        logs)         customer)       context)       updates)
```

### Registered Security Events
- `UserRegistered`: Dispatched upon successful account creation. Includes identity UUID.
- `EmailVerified`: Dispatched when users click their validation token.
- `SessionStarted`: Logged upon successful user login. Includes device footprint.
- `SessionEnded`: Dispatched during logout or token revocation.
- `PasswordChanged`: Published when credentials are changed or reset.
- `WorkspaceCreated`: Dispatched when a new workspace is created.
- `UserInvited`: Published when an organization administrator sends a member invitation.
- `RoleAssigned`: Dispatched when member roles are modified.
- `AccountDeleted`: Flags account deletion, triggering downstream resource cleanup.

---

## 2. Platform Audit Manager

The `AuditManager` registers security-relevant user actions in a read-only database log:

- **Logins / Logouts**: Device type and geo-IP details.
- **Credential Modifications**: Password resets and key registration updates.
- **Resource Ownership Shifts**: Workspace deletions or role assignments.
- **Security Updates**: Permission assignments and organization invitations.

### Audit Log Schema Model
```json
{
  "event_id": "aud_90234-92384",
  "timestamp": "2026-07-18T16:00:00Z",
  "actor_id": "usr_78912-32948",
  "action": "ROLE_ASSIGNED",
  "target_type": "USER_MAPPING",
  "target_id": "usr_90234-11029",
  "context": {
    "organization_id": "org_alphas_01",
    "old_role": "VIEWER",
    "new_role": "RESEARCHER"
  },
  "client_ip": "192.168.1.15"
}
```
---

## 3. Storage Restrictions

Audit logs are stored in a dedicated partition. Once written, they cannot be updated or deleted by users or application workloads.

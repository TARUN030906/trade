# Identity & Workspace Platform — Authentication & Sessions

> Authentication adapters configurations, OAuth implementations, and Session manager database states.

---

## 1. Authentication Pipelines

The `AuthenticationService` provides multiple authentication pathways to secure user access:

- **Email & Password**: Traditional verification using secure **bcrypt** password hashing.
- **Federated OAuth**: Support for Google, GitHub, and Microsoft login flows. The service exchanges authorization codes for user details and registers the identity in the system.
- **Passkeys (Planned Extension)**: W3C WebAuthn credentials verification using hardware keys or biometric scanners.
- **MFA (Planned Extension)**: Time-based One-Time Passwords (TOTP) through applications such as Google Authenticator.

---

## 2. Multi-Device Session Management

The `SessionManager` tracks and administers active connections across customer devices:

- **Concurrent Sessions**: Allows users to login simultaneously from multiple devices (e.g. mobile app and desktop browser).
- **Session Revocation**: Provides endpoints to instantly invalidate a session (e.g. logging out a remote device or invalidating compromised tokens).
- **Trusted Devices**: Remembers verified devices to bypass MFA checks for a set period.

```
       [ Client Application ] ──► (Login with Token / Credential)
                 │
                 ▼
       [ JWT Token Validator ] ──► (Verifies Signature & Expiry)
                 │
                 ▼
       ┌───────────────────────────────┐
       │   Redis Session Repository    │
       │ (Tracks active session token) │
       └──────────────┬────────────────┘
                      ▼
       [ If Revoked or Expired ] ──► (Reject Request)
```

---

## 3. Session Persistence Schema

Session data is stored in the cache layer to enable instate verification:

```json
{
  "session_id": "sess_90812_23948",
  "identity_id": "usr_78912-32948",
  "device": {
    "ip_address": "192.168.1.15",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...",
    "device_type": "DESKTOP"
  },
  "created_at": "2026-07-18T16:00:00Z",
  "expires_at": "2026-07-25T16:00:00Z",
  "is_revoked": false
}
```
---

## 4. Account Recovery Flow

- **Password Reset**: Generates temporary, single-use reset tokens (valid for 15 minutes) sent via email.
- **Security Codes**: Allows users to input backup codes to regain account access if they lose their trust credentials.

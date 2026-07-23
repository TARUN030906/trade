# Identity & Workspace Platform — Testing Strategy

> Pytest authorization gates unit tests, token revocation verifications, and future passkey integration templates.

---

## 1. Automated Integration & Testing

The access control verification layers, token revocation filters, and tenant isolation flows are validated using our pytest suite.

### 1.1 Authorization Gate Verification

```python
import pytest
from src.authorization.rbac import PermissionsValidator

def test_rbac_user_permission_validation():
    """
    Given a user JWT token with RESEARCHER role claims
    When attempting to execute a "create:strategy" action
    Then the PermissionsValidator must approve the request and return True.
    """
    validator = PermissionsValidator()
    
    # Configure mock researcher token claims
    user_claims = {
        "identity_id": "usr_01",
        "role": "RESEARCHER",
        "permissions": ["view:dashboard", "create:strategy", "run:backtest"]
    }
    
    # Verify allowed action
    has_access = validator.authorize_action(user_claims, required_permission="create:strategy")
    assert has_access is True
    
    # Verify disallowed admin action
    has_admin_access = validator.authorize_action(user_claims, required_permission="invite:members")
    assert has_admin_access is False
```

### 1.2 Session Token Revocation Verification

```python
import pytest
from src.sessions.session_manager import SessionManager

def test_session_token_revocation():
    """
    Given an active user session token registration in the session store
    When the session is revoked (e.g. on logout)
    Then checking the session validation must fail and return False.
    """
    manager = SessionManager()
    
    mock_token = "sess_token_90234"
    identity_id = "usr_01"
    
    # Register active session
    manager.create_session(mock_token, identity_id)
    assert manager.is_session_valid(mock_token) is True
    
    # Revoke session
    manager.revoke_session(mock_token)
    
    # Verify status is now invalid
    assert manager.is_session_valid(mock_token) is False
```

---

## 2. Platform Extensibility

To integrate a new verification pathway (e.g. hardware passkeys / WebAuthn):
1. **Implement WebAuthn Handlers**: Create dedicated endpoints in `src/identity/auth_service.py` to register and verify credentials from public key credentials.
2. **Assign Custom Role Scopes**: Add dynamic roles in `config/permissions_matrix.json` to configure access levels.

import pytest
import uuid
import json
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from core.models.security import SecurityPolicy, SystemSecret, SecurityIncident, SecurityPostureSnapshot, SecurityAuditLogEntry
from core.services.personalization.security_service import EncryptionService, SecretsConfigManager, SessionSecurityManager, ThreatDetectionEngine, PostureCompilerService

# Reuse mock helpers
class MockResult:
    def __init__(self, items):
        self.items = items
    def scalars(self):
        return self
    def first(self):
        return self.items[0] if self.items else None
    def all(self):
        return self.items
    def scalar(self):
        return self.items[0] if self.items else 0

@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.execute = AsyncMock()
    return db

def test_aes_field_encryption():
    """Test encrypting and decrypting sensitive data using generated keys."""
    raw_key = EncryptionService.generate_random_encryption_key()
    original_secret = "alphaforge_super_secure_db_credential_100%"
    
    encrypted = EncryptionService.encrypt_field(original_secret, raw_key)
    assert encrypted != original_secret
    
    decrypted = EncryptionService.decrypt_field(encrypted, raw_key)
    assert decrypted == original_secret

@pytest.mark.asyncio
async def test_secrets_rotating_versions(mock_db):
    """Test storing the secret, encrypting, and upgrading versions on update."""
    secret_key = "production.slack.webhook_url"
    raw_val = "https://hooks.slack.com/services/123/456"
    
    # 1. Mock empty find return
    mock_db.execute.return_value = MockResult([])
    
    secret_rec = await SecretsConfigManager.store_secret(
        db=mock_db,
        secret_key=secret_key,
        secret_value=raw_val,
        secret_type="webhook_key"
    )
    
    assert secret_rec.version == 1
    assert mock_db.add.called
    
    # 2. Mock existing update rotation return
    mock_db.execute.return_value = MockResult([secret_rec])
    
    updated_rec = await SecretsConfigManager.store_secret(
        db=mock_db,
        secret_key=secret_key,
        secret_value="https://hooks.slack.com/services/updated",
        secret_type="webhook_key"
    )
    
    assert updated_rec.version == 2
    assert updated_rec.encrypted_value is not None

@pytest.mark.asyncio
async def test_redis_session_revocation():
    """Test registering sessions, getting active listing, and calling del keys."""
    mock_redis = AsyncMock()
    mock_redis.hgetall = AsyncMock(return_value={
        b"sess_01": b'{"session_id": "sess_01", "device": "Android Shell"}'
    })
    
    user_id = uuid.uuid4()
    sess_id = uuid.uuid4()
    
    with patch("core.cache.base.cache_manager.get_client", AsyncMock(return_value=mock_redis)):
        await SessionSecurityManager.register_session(user_id, sess_id, "Chrome desktop")
        assert mock_redis.hset.called
        
        active = await SessionSecurityManager.get_active_sessions(user_id)
        assert len(active) == 1
        assert active[0]["session_id"] == "sess_01"
        
        await SessionSecurityManager.revoke_session(user_id, sess_id)
        assert mock_redis.hdel.called

@pytest.mark.asyncio
async def test_failed_login_brute_force_lockout(mock_db):
    """Test incrementing failure counts in Redis, triggering security incident logging."""
    mock_redis = MagicMock()
    mock_pipeline = MagicMock()
    mock_pipeline.execute = AsyncMock(return_value=[5, True]) # Exceeds limit
    mock_redis.pipeline.return_value = mock_pipeline
    
    with patch("core.cache.base.cache_manager.get_client", AsyncMock(return_value=mock_redis)):
        blocked = await ThreatDetectionEngine.log_failed_login(
            db=mock_db,
            username="investor_mike",
            client_ip="192.0.2.1"
        )
        
        assert blocked is True
        # Verify db security incident addition
        assert mock_db.add.called

@pytest.mark.asyncio
async def test_posture_risk_score_evaluation(mock_db):
    """Test compilation of security policy posture snapshot score degradation."""
    org_id = uuid.uuid4()
    policy = SecurityPolicy(name="Corp Policy", mfa_required=True, is_active=True)
    
    # Mocking first query execution for active policies, second count check query return 2 incidents
    mock_db.execute.side_effect = [
        MockResult([policy]), # policies
        MockResult([2])      # open incidents count
    ]
    
    snap = await PostureCompilerService.compile_posture_snapshot(mock_db, org_id)
    assert snap.risk_score == 60 # 100 - (2 * 20)
    assert snap.mfa_coverage_pct == 100.0
    assert "Corp Policy" in snap.active_security_policies

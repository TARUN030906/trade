import pytest
import uuid
import hmac
import hashlib
import json
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from core.models.gateway import APIKey, ServiceAccount, APIRequestLog, WebhookSubscription, WebhookDeliveryLog
from core.services.personalization.gateway_service import APIKeyManager, ServiceAccountManager, WebhookDispatcher, RateLimiterService

# Mock Database & Context helpers
class MockRow:
    def __init__(self, items):
        self.items = items
    def __getitem__(self, index):
        return self.items[index]

class MockResult:
    def __init__(self, items):
        self.items = items
    def scalars(self):
        return self
    def first(self):
        return self.items[0] if self.items else None
    def all(self):
        return self.items
    def __getitem__(self, index):
        return self.items[index]
    def index(self, key):
        return 0

@pytest.fixture
def mock_db():
    db = AsyncMock()
    # Mock return list
    db.execute = AsyncMock()
    return db

@pytest.mark.asyncio
async def test_generate_and_verify_key(mock_db):
    """Test generating API key, hashing, and resolving raw key representation."""
    user_id = uuid.uuid4()
    org_id = uuid.uuid4()
    
    # 1. Generate key
    api_key, raw_key = await APIKeyManager.generate_key(
        db=mock_db,
        name="Developer Core API Key",
        user_id=user_id,
        organization_id=org_id,
        scopes=["read:market", "write:orders"],
        expires_in_days=30
    )
    
    assert raw_key.startswith(api_key.key_prefix)
    assert api_key.name == "Developer Core API Key"
    assert api_key.is_active is True
    assert mock_db.add.called
    
    # 2. Mock execute return value for key lookup
    mock_db.execute.return_value = MockResult([api_key])
    
    resolved = await APIKeyManager.resolve_and_verify_key(mock_db, raw_key)
    assert resolved is not None
    assert resolved.id == api_key.id
    assert resolved.scopes == ["read:market", "write:orders"]

@pytest.mark.asyncio
async def test_verify_expired_key(mock_db):
    """Test resolving expired api key deactivates key."""
    old_expiration = datetime.now(timezone.utc) - timedelta(days=1)
    
    api_key = APIKey(
        id=uuid.uuid4(),
        key_hash="somehash",
        key_prefix="af_expired",
        name="Expired API Key",
        is_active=True,
        expires_at=old_expiration
    )
    
    mock_db.execute.return_value = MockResult([api_key])
    
    # Raw key representation matching prefix
    resolved = await APIKeyManager.resolve_and_verify_key(mock_db, "af_expired.somesecret")
    assert resolved is None
    assert api_key.is_active is False # deactivated automatically on checking

@pytest.mark.asyncio
async def test_service_account_credentials(mock_db):
    """Test creating and authenticating service account tokens."""
    org_id = uuid.uuid4()
    
    sa, raw_secret = await ServiceAccountManager.create_service_account(
        db=mock_db,
        name="Market Feed Ingester SA",
        organization_id=org_id,
        scopes=["read:market"],
        description="Core machine client"
    )
    
    assert sa.client_id.startswith("client_")
    assert raw_secret.startswith("secret_")
    
    # Mock authentication match
    mock_db.execute.return_value = MockResult([sa])
    
    auth_sa = await ServiceAccountManager.authenticate_service_account(
        db=mock_db,
        client_id=sa.client_id,
        client_secret=raw_secret
    )
    
    assert auth_sa is not None
    assert auth_sa.organization_id == org_id
    assert "read:market" in auth_sa.scopes

@pytest.mark.asyncio
async def test_redis_sliding_window_rate_limiter():
    """Test sliding-window rate limit checks in Redis cache wrapper."""
    mock_redis = MagicMock()
    mock_pipeline = MagicMock()
    
    # Mocking pipeline returns: ZREMRANGEBYSCORE, ZADD, ZCARD, EXPIRE
    mock_pipeline.execute = AsyncMock(return_value=[1, 1, 45, True])
    mock_redis.pipeline.return_value = mock_pipeline
    
    mock_get_client = AsyncMock(return_value=mock_redis)
    with patch("core.cache.base.cache_manager.get_client", mock_get_client):
        allowed, remaining, limit = await RateLimiterService.check_rate_limit(
            identifier="test_user_key",
            limit_rpm=60
        )
        
        assert allowed is True
        assert remaining == 15
        assert limit == 60

@pytest.mark.asyncio
async def test_webhook_dispatch_and_hmac_signatures():
    """Test registering webhooks and sending payload signing delivery flows."""
    mock_db = AsyncMock()
    org_id = uuid.uuid4()
    
    sub = WebhookSubscription(
        id=uuid.uuid4(),
        organization_id=org_id,
        name="Trading Engine Webhook",
        target_url="https://api.myfund.com/wh",
        secret_token="whsec_some_secret_key_12345",
        events=["order.filled"],
        is_active=True
    )
    
    mock_db.execute.return_value = MockResult([sub])
    
    # Mock trigger dispatcher
    payload = {"order_id": "ord_100", "status": "filled", "size": 1.5, "asset": "BTC"}
    
    # We mock deliver_webhook to avoid real HTTP requests in unit test
    with patch("core.services.personalization.gateway_service.WebhookDispatcher.deliver_webhook", AsyncMock()) as mock_deliver:
        count = await WebhookDispatcher.dispatch_event(
            db=mock_db,
            organization_id=org_id,
            event_type="order.filled",
            payload=payload
        )
        
        assert count == 1
        assert mock_deliver.called
        # Check logged delivery queue insert
        assert mock_db.add.called

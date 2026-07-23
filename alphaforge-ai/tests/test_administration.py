import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
import sys
import os
import uuid
from datetime import datetime, timezone

# Add api directory to import paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

# Set TESTING environment variable before importing main/app to bypass CSRF checks
os.environ["TESTING"] = "true"

from core.cache.base import cache_manager

# Mock Redis client returned by cache_manager.get_client()
mock_redis = AsyncMock()
mock_redis.ping.return_value = True
mock_redis.get.return_value = None
mock_redis.set.return_value = True
mock_redis.publish.return_value = 1
cache_manager.get_client = MagicMock(return_value=mock_redis)

from main import app, get_redis_client
from database import get_db_session
from core.dependencies.auth import get_current_active_user
from core.models.foundation import User
from core.models.admin_models import (
    PlatformFeatureFlag,
    PlatformConfiguration,
    PlatformGovernanceSnapshot,
    PlatformAuditLog
)

# Mocked User instance
mock_admin_user = User(
    id=uuid.uuid4(),
    username="testuser",
    email="admin@alphaforge.ai",
    display_name="Enterprise Superadmin",
    is_active=True,
    is_deleted=False,
    is_email_verified=True,
)
mock_admin_user.role = "superadmin"

# Dependency mock overrides
async def mock_get_current_active_user():
    return mock_admin_user

async def mock_db_session():
    db = AsyncMock()
    
    # Mock FeatureFlag return list
    mock_flag1 = PlatformFeatureFlag(
        id=uuid.uuid4(),
        name="ai_assistant_sandbox",
        description="Enable sandbox models for AI player testing",
        is_enabled=True,
        percentage_rollout=100,
        target_workspaces=[],
        target_organizations=[],
        target_users=[]
    )
    mock_flag1.created_at = datetime.now(timezone.utc)
    mock_flag1.updated_at = datetime.now(timezone.utc)

    # Mock Config return list
    mock_config = PlatformConfiguration(
        id=uuid.uuid4(),
        key="api_rate_limits",
        value={"max_requests": 600, "window_size_seconds": 60},
        description="Default API throttle windows"
    )
    mock_config.created_at = datetime.now(timezone.utc)
    mock_config.updated_at = datetime.now(timezone.utc)

    # Mock AuditLog return list
    mock_audit = PlatformAuditLog(
        id=uuid.uuid4(),
        user_id=mock_admin_user.id,
        user_email="admin@alphaforge.ai",
        action="FLAG_TOGGLED",
        entity_type="FeatureFlag",
        entity_id="ai_assistant_sandbox",
        old_value={"is_enabled": False},
        new_value={"is_enabled": True},
        ip_address="127.0.0.1"
    )
    mock_audit.created_at = datetime.now(timezone.utc)

    # Mock execute sequences
    class MockResult:
        def __init__(self, items):
            self.items = items
        def scalars(self):
            class MockScalars:
                def __init__(self, scalar_items):
                    self.scalar_items = scalar_items
                def all(self):
                    return self.scalar_items
                def first(self):
                    return self.scalar_items[0] if self.scalar_items else None
            return MockScalars(self.items)

    async def mock_execute(stmt):
        stmt_str = str(stmt).lower()
        if "platform_feature_flags" in stmt_str:
            if "platform_feature_flags.name" in stmt_str and "platform_feature_flags.id" not in stmt_str:
                return MockResult(["ai_assistant_sandbox"])
            return MockResult([mock_flag1])
        elif "platform_configurations" in stmt_str:
            return MockResult([mock_config])
        elif "platform_audit_logs" in stmt_str:
            return MockResult([mock_audit])
        elif "users" in stmt_str:
            return MockResult([mock_admin_user])
        return MockResult([])

    db.execute = mock_execute
    yield db

async def mock_redis_client():
    client = AsyncMock()
    client.ping.return_value = True
    client.get.return_value = None
    client.set.return_value = True
    client.publish.return_value = 1
    yield client

app.dependency_overrides[get_current_active_user] = mock_get_current_active_user
app.dependency_overrides[get_db_session] = mock_db_session
app.dependency_overrides[get_redis_client] = mock_redis_client

client = TestClient(app)

def test_get_governance_snapshot():
    response = client.get("/admin-gateway/governance/snapshot")
    assert response.status_code == 200
    data = response.json()
    assert "active_users" in data
    assert "queue_health" in data
    assert "service_health_summary" in data

def test_list_feature_flags():
    response = client.get("/admin-gateway/flags")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "ai_assistant_sandbox"

def test_create_or_update_feature_flag():
    payload = {
        "name": "ai_assistant_sandbox",
        "description": "Updated feature flag description",
        "is_enabled": True,
        "percentage_rollout": 85
    }
    response = client.post("/admin-gateway/flags", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "ai_assistant_sandbox"

def test_list_configurations():
    response = client.get("/admin-gateway/configs")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["key"] == "api_rate_limits"

def test_update_configuration():
    payload = {
        "key": "api_rate_limits",
        "value": {"max_requests": 1000},
        "description": "High throughput settings"
    }
    response = client.post("/admin-gateway/configs", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["key"] == "api_rate_limits"

def test_get_users_list():
    response = client.get("/admin-gateway/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["username"] == "testuser"

def test_trigger_maintenance_start():
    response = client.post("/admin-gateway/ops/maintenance", json={"action": "start"})
    assert response.status_code == 200
    assert response.json()["status"] == "maintenance_started"

def test_trigger_maintenance_complete():
    response = client.post("/admin-gateway/ops/maintenance", json={"action": "complete"})
    assert response.status_code == 200
    assert response.json()["status"] == "maintenance_completed"

def test_get_audit_logs():
    response = client.get("/admin-gateway/audit")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["action"] == "FLAG_TOGGLED"

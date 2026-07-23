import os
os.environ["TESTING"] = "true"

import pytest
import uuid
import json
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.plugin import PluginExecutionSnapshot
from core.services.plugin_engine import (
    PluginManifestValidator,
    PermissionManager,
    CapabilityManager,
    PluginSandboxRuntime,
    DeveloperSDKEngine
)

mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "plugin_dev"
    display_name = "Sandbox Architect"
    email = "sdk@alphaforge.ai"
    is_active = True
    is_deleted = False

class MockRedis:
    async def publish(self, channel, message):
        return 1
    async def set(self, key, value, ex=None):
        return True
    async def get(self, key):
        return None

@pytest.fixture
def client_fixture():
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    from core.dependencies.auth import get_current_active_user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# 1. Engine & Security Tests
# ---------------------------------------------------------------------------

def test_manifest_validator():
    bad_manifest_no_fields = {"version": "1.0.0"}
    res_bad = PluginManifestValidator.validate_manifest(bad_manifest_no_fields)
    assert res_bad["valid"] is False
    assert "Missing mandatory identifier fields" in res_bad["reason"]

    bad_sig = {
        "plugin_id": "plg_test",
        "version": "1.0.0",
        "publisher_id": "pub_1",
        "digital_signature": "invalid_sig_key"
    }
    res_sig = PluginManifestValidator.validate_manifest(bad_sig)
    assert res_sig["valid"] is False
    assert "Digital signature validation failed" in res_sig["reason"]

    good_manifest = {
        "plugin_id": "plg_test",
        "version": "1.0.0",
        "publisher_id": "pub_1",
        "digital_signature": "sig_verified_key",
        "capabilities": ["MARKET_DATA_API"],
        "permissions": {"api_rate_limit": 60}
    }
    res_good = PluginManifestValidator.validate_manifest(good_manifest)
    assert res_good["valid"] is True
    assert "MARKET_DATA_API" in res_good["capabilities"]


def test_permission_and_capability_limits():
    # Permission checks
    perms = {"actions": ["query_metric", "write_feed"]}
    assert PermissionManager.check_permission(perms, "query_metric") is True
    assert PermissionManager.check_permission(perms, "delete_records") is False

    # Rate limits checks
    perms_rate = {"api_rate_limit": 10}
    assert PermissionManager.check_rate_limits(perms_rate, 5) is True
    assert PermissionManager.check_rate_limits(perms_rate, 11) is False

    # Capability checks
    caps = ["MARKET_DATA_API", "CHART_API"]
    assert CapabilityManager.check_capability(caps, "MARKET_DATA_API") is True
    assert CapabilityManager.check_capability(caps, "PORTFOLIO_API") is False


@pytest.mark.asyncio
async def test_sandbox_runtime_limits():
    def dummy_func(a, b):
        return a * b

    # Under memory allowance
    limits_good = {"memory_limit_mb": 64.0, "simulated_mem": 22.4}
    res_good = await PluginSandboxRuntime.execute_sandboxed(dummy_func, [5, 4], limits_good)
    assert res_good["success"] is True
    assert res_good["result"] == 20

    # Over memory allowance
    limits_bad = {"memory_limit_mb": 16.0, "simulated_mem": 24.5}
    res_bad = await PluginSandboxRuntime.execute_sandboxed(dummy_func, [5, 4], limits_bad)
    assert res_bad["success"] is False
    assert "OutOfMemoryError" in res_bad["error"]


# ---------------------------------------------------------------------------
# 2. REST Router API Integration Testing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_plugin_routes(client_fixture):
    mock_snapshot = PluginExecutionSnapshot(
        plugin_id="plg_rsi_alert",
        version="1.2.0",
        publisher_id="pub_1",
        granted_capabilities=["CHART_API"],
        active_permissions={"api_rate_limit": 60},
        runtime_state="ACTIVE",
        resource_usage={"cpu_pct": 0.0, "memory_mb": 0.0},
        api_call_metrics={"calls": 0, "errors": 0},
        error_log_summary=["Plugin installed."]
    )

    async def mock_execute(query, *args, **kwargs):
        res = Mock()
        res.scalars.return_value.first.return_value = mock_snapshot
        res.scalars.return_value.all.return_value = [mock_snapshot]
        return res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. POST /install
    install_payload = {
        "manifest": {
            "plugin_id": "plg_rsi_alert",
            "version": "1.2.0",
            "publisher_id": "pub_1",
            "digital_signature": "sig_verified_key",
            "capabilities": ["CHART_API"],
            "permissions": {"api_rate_limit": 60}
        }
    }
    resp_install = client_fixture.post("/plugin/install", json=install_payload)
    assert resp_install.status_code == 201
    assert resp_install.json()["plugin_id"] == "plg_rsi_alert"

    # 2. GET /marketplace
    resp_market = client_fixture.get("/plugin/marketplace")
    assert resp_market.status_code == 200
    assert len(resp_market.json()) > 0

    # 3. POST /toggle
    resp_toggle = client_fixture.post("/plugin/toggle/plg_rsi_alert?active=false")
    assert resp_toggle.status_code == 200
    assert resp_toggle.json()["active"] is False

    # 4. POST /execute/{plugin_id} with required capabilities match success
    resp_exec_ok = client_fixture.post("/plugin/execute/plg_rsi_alert?required_capability=CHART_API")
    assert resp_exec_ok.status_code == 200
    assert resp_exec_ok.json()["execute_status"] == "COMPLETED"

    # 5. POST /execute/{plugin_id} with unauthorized capabilities checks
    resp_exec_fail = client_fixture.post("/plugin/execute/plg_rsi_alert?required_capability=RISK_API")
    assert resp_exec_fail.status_code == 403
    assert "SecurityException" in resp_exec_fail.json()["detail"]

    # 6. GET /sdk/boilerplate
    resp_sdk = client_fixture.get("/plugin/sdk/boilerplate?plugin_id=plg_volume_profile&language=ts")
    assert resp_sdk.status_code == 200
    assert resp_sdk.json()["plugin_id"] == "plg_volume_profile"

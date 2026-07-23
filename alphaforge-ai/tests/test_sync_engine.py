import os
os.environ["TESTING"] = "true"

import pytest
import uuid
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from core.dependencies.auth import get_current_active_user
from core.models.personalization import WorkspaceConfigSnapshot, UserDevice, DeviceSynchronizationSnapshot, OfflineOperationLog

# Mock user for auth dependency override
mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "testuser"
    email = "test@example.com"
    is_active = True

@pytest.fixture
def client():
    # Override current active user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_device_registration_lifecycle(client):
    """
    Tests registering, listing and revoking trust for devices.
    """
    mock_device = UserDevice(
        id=uuid.uuid4(),
        user_id=mock_user_id,
        device_id="dev-12345",
        device_name="Test Phone",
        device_type="mobile",
        is_trusted=True,
        push_subscription={"endpoint": "https://push.com/123"},
        last_seen_at=datetime.now(timezone.utc),
        created_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Mock first returns for get/update check, then listing
        mock_res.scalars.return_value.first.return_value = mock_device
        mock_res.scalars.return_value.all.return_value = [mock_device]
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    
    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Test POST /personalization/devices/register
    reg_payload = {
        "device_id": "dev-12345",
        "device_name": "Test Phone",
        "device_type": "mobile",
        "push_subscription": {"endpoint": "https://push.com/123"}
    }
    resp = client.post("/personalization/devices/register", json=reg_payload)
    assert resp.status_code == 200
    assert resp.json()["device_id"] == "dev-12345"
    assert resp.json()["device_name"] == "Test Phone"

    # 2. Test GET /personalization/devices
    resp_list = client.get("/personalization/devices")
    assert resp_list.status_code == 200
    assert len(resp_list.json()) == 1
    assert resp_list.json()[0]["device_id"] == "dev-12345"

    # 3. Test POST /personalization/devices/revoke/{device_id}
    resp_revoke = client.post("/personalization/devices/revoke/dev-12345")
    assert resp_revoke.status_code == 200
    assert resp_revoke.json()["status"] == "revoked"

@pytest.mark.asyncio
async def test_synchronization_snapshot_processing(client):
    """
    Tests syncing client operations log with resolver & layout updates.
    """
    ws_id = "test-ws-sync"
    mock_snapshot = WorkspaceConfigSnapshot(
        id=uuid.uuid4(),
        workspace_id=ws_id,
        user_id=mock_user_id,
        config_version=2,
        theme="dark",
        preferences={"language": "en"},
        dashboard_layouts={},
        chart_layouts={},
        watchlists={},
        shortcuts={},
        widget_configs={},
        startup_configs={},
        device_metadata={"client_id": "dev-12345"},
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    mock_sync_track = DeviceSynchronizationSnapshot(
        id=uuid.uuid4(),
        sync_id=uuid.uuid4(),
        device_id="dev-12345",
        user_id=mock_user_id,
        workspace_id=ws_id,
        client_version=2,
        op_log_version=5,
        pending_operations=[],
        sync_status="COMPLETED",
        conflict_summary=None,
        last_successful_sync=datetime.now(timezone.utc),
        network_state={"online": True},
        cache_version="1.0.0",
        data_freshness="FRESH",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Alternating query matches for snapshot, then sync track
        mock_res.scalars.return_value.first.side_effect = [
            mock_snapshot,  # Fetch WorkspaceConfigSnapshot
            mock_sync_track # Fetch DeviceSynchronizationSnapshot
        ]
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.flush = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # Payload with changes to watchlist (CREATE), preferences (UPDATE) and theme (UPDATE)
    sync_payload = {
        "device_id": "dev-12345",
        "workspace_id": ws_id,
        "client_version": 2,
        "op_log_version": 6,
        "pending_ops_count": 3,
        "network_state": {"online": True, "latency": 15, "bandwidth": 100},
        "cache_version": "1.0.0",
        "local_operations": [
            {
                "operation_type": "CREATE",
                "entity_type": "watchlist",
                "entity_id": "watchlist-tech",
                "payload": {"name": "Tech Stocks", "symbols": ["AAPL", "MSFT"]},
                "client_timestamp": datetime.now(timezone.utc).isoformat(),
                "op_log_version": 6
            },
            {
                "operation_type": "UPDATE",
                "entity_type": "preferences",
                "entity_id": "settings",
                "payload": {"language": "de", "display_density": "COZY"},
                "client_timestamp": datetime.now(timezone.utc).isoformat(),
                "op_log_version": 7
            }
        ]
    }

    resp = client.post("/personalization/sync/snapshot", json=sync_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "sync_snapshot" in data
    assert "workspace_config" in data
    assert data["workspace_config"]["config_version"] == 3
    assert data["workspace_config"]["preferences"]["language"] == "de"
    assert "watchlist-tech" in data["workspace_config"]["watchlists"]

@pytest.mark.asyncio
async def test_push_notifications_and_simulation(client):
    """
    Tests registering push settings and simulating alerts.
    """
    mock_device = UserDevice(
        id=uuid.uuid4(),
        user_id=mock_user_id,
        device_id="dev-12345",
        device_name="Test UI",
        is_trusted=True
    )

    async def mock_execute(*args, **kwargs):
        res = Mock()
        res.scalars.return_value.first.return_value = mock_device
        return res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Subscribe
    sub_payload = {
        "device_id": "dev-12345",
        "subscription": {"endpoint": "https://fcm.googleapis.com/123", "keys": {"auth": "a", "p256dh": "b"}}
    }
    resp_sub = client.post("/personalization/push/subscribe", json=sub_payload)
    assert resp_sub.status_code == 200
    assert resp_sub.json()["status"] == "subscribed"

    # 2. Simulate Alert publishing
    sim_payload = {
        "alert_type": "risk",
        "message": "Leverage warning threshold exceeded on BTC-USD position."
    }
    resp_sim = client.post("/personalization/push/simulate", json=sim_payload)
    assert resp_sim.status_code == 200
    assert resp_sim.json()["status"] == "simulated"
    assert resp_sim.json()["alert_type"] == "risk"

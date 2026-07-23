import os
os.environ["TESTING"] = "true"

import pytest
import uuid
import urllib.parse
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from apps.api.main import app
from database import get_db_session
from core.models.personalization import WorkspaceConfigSnapshot, WorkspaceConfigHistory
from core.services.personalization.manager import PreferenceManager, ThemeManager, ShortcutManager, WatchlistManager
from core.services.personalization.layouts import LayoutManager
from core.services.personalization.sync import ConfigVersionManager, workspace_sync_manager

@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_preference_manager_merges():
    current = {"theme": "light", "language": "de"}
    updates = {"language": "ja", "timezone": "IST"}
    merged = PreferenceManager.merge_preferences(current, updates)
    assert merged["theme"] == "light"
    assert merged["language"] == "ja"
    assert merged["timezone"] == "IST"
    assert merged["display_density"] == "COZY"

def test_theme_validation():
    assert ThemeManager.validate_theme("oled-black") == "oled-black"
    assert ThemeManager.validate_theme("invalid-theme") == "dark"

def test_shortcut_merges():
    current = [{"action": "global.search", "key_bind": "Ctrl+K"}]
    updates = [{"action": "global.search", "key_bind": "Ctrl+Shift+K"}]
    merged = ShortcutManager.merge_shortcuts(current, updates)
    assert len(merged) == 1
    assert merged[0]["key_bind"] == "Ctrl+Shift+K"

def test_watchlist_inputs_exports():
    watchlist = {
        "name": "Tech",
        "symbols": ["AAPL", "MSFT"],
        "pinned_symbols": ["AAPL"]
    }
    csv_str = WatchlistManager.parse_watchlist_export(watchlist, "csv")
    assert "AAPL,True" in csv_str
    
    parsed = WatchlistManager.parse_watchlist_import(csv_str, "csv")
    assert parsed["symbols"] == ["AAPL", "MSFT"]
    assert parsed["pinned_symbols"] == ["AAPL"]

def test_layout_parsing():
    layouts = {
        "active_grid_id": "cust",
        "grids": {
            "cust": {
                "name": "Custom",
                "widgets": [{"id": "w1", "type": "ticker-tape", "x": 0, "y": 0, "w": 4, "h": 2}]
            }
        }
    }
    parsed = LayoutManager.validate_and_parse_dashboard_layout(layouts)
    assert parsed["active_grid_id"] == "cust"
    assert len(parsed["grids"]["cust"]["widgets"]) == 1

@pytest.mark.asyncio
async def test_rest_api_personalization(client):
    ws_id = "test_sync_workspace"
    user_id = str(uuid.uuid4())
    
    # Mocking Database
    mock_snapshot = WorkspaceConfigSnapshot(
        id=uuid.uuid4(),
        workspace_id=ws_id,
        user_id=uuid.UUID(user_id),
        config_version=2,
        theme="cyberpunk",
        preferences={"language": "ja"},
        dashboard_layouts={},
        chart_layouts={},
        watchlists={},
        shortcuts={},
        widget_configs={},
        startup_configs={},
        device_metadata={"client": "test"},
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        mock_res.scalars.return_value.first.return_value = mock_snapshot
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.add = Mock() # db.add is synchronous in SQLAlchemy AsyncSession

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Fetch snapshot
    resp = client.get(f"/personalization/snapshots?workspace_id={ws_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["config_version"] == 2
    assert data["theme"] == "cyberpunk"
    
    # 2. Synchronize config
    payload = {
        "workspace_id": ws_id,
        "user_id": user_id,
        "config_version": 3,
        "theme": "dark",
        "preferences": {"language": "en"},
        "dashboard_layouts": {},
        "chart_layouts": {},
        "watchlists": {},
        "shortcuts": {},
        "widget_configs": {},
        "startup_configs": {},
        "device_metadata": {"client": "test"}
    }
    
    resp_s = client.post("/personalization/sync", json=payload)
    assert resp_s.status_code == 200
    synced_data = resp_s.json()
    assert synced_data["config_version"] == 3
    assert synced_data["theme"] == "dark"
    
    # 3. Export watchlist
    resp_e = client.get(f"/personalization/watchlists/export?workspace_id={ws_id}&format_type=json")
    assert resp_e.status_code == 200
    assert "format" in resp_e.json()

    # 4. Import watchlist
    import_payload = "Symbol,Pinned\nTSLA,true\nNVDA,false"
    encoded_payload = urllib.parse.quote(import_payload)
    resp_i = client.post(f"/personalization/watchlists/import?format_type=csv&content={encoded_payload}")
    assert resp_i.status_code == 200
    assert resp_i.json()["symbols"] == ["TSLA", "NVDA"]

import os
os.environ["TESTING"] = "true"
import pytest
import uuid
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.services.replay_clock import SimulationClock, ReplayTimelineManager
from core.models.replay import ReplaySession, SimulationStateSnapshot, ReplayBookmark

# Mocked IDs
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "test_replay_user"
    display_name = "Replay Tester"
    email = "test@alphaforge.ai"
    avatar_url = "https://example.com/avatar.png"
    is_active = True
    is_deleted = False

class MockRedis:
    def __init__(self):
        pass
    async def publish(self, channel, message):
        return 1
    async def set(self, key, value, ex=None):
        return True

@pytest.fixture
def client():
    # Override authentication dependencies
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    from core.dependencies.auth import get_current_active_user
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

# ---------------------------------------------------------------------------
# 1. Unit Tests for Simulation Clock
# ---------------------------------------------------------------------------
def test_clock_initialization_and_states():
    start = datetime(2026, 7, 21, 9, 0, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=6)
    clock = SimulationClock(start_time=start, end_time=end, speed=2.0)
    
    assert clock.virtual_time == start
    assert clock.speed == 2.0
    assert clock.status == "paused"
    
    clock.play()
    assert clock.status == "playing"
    
    clock.pause()
    assert clock.status == "paused"

def test_clock_ticks_and_seeks():
    start = datetime(2026, 7, 21, 9, 0, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=6)
    clock = SimulationClock(start_time=start, end_time=end, speed=5.0)
    
    # Tick with speed 5.0 and time_delta 1 second -> virtual time advances by 5 seconds
    clock.play()
    clock.last_tick_real_time = 1000.0
    new_time = clock.adv_time(1001.0)
    assert clock.virtual_time == start + timedelta(seconds=5)
    assert new_time == clock.virtual_time

    # Seek
    target = start + timedelta(minutes=30)
    clock.seek_to(target)
    assert clock.virtual_time == target

# ---------------------------------------------------------------------------
# 2. Unit Tests for Replay Timeline Manager
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_timeline_manager_sorting_and_iteration():
    start_time = datetime(2026, 7, 21, 9, 0, 0, tzinfo=timezone.utc)
    
    events = [
        {"timestamp": start_time + timedelta(seconds=15), "event_type": "tick", "data": {"price": 100.5}},
        {"timestamp": start_time + timedelta(seconds=5), "event_type": "tick", "data": {"price": 100.1}},
        {"timestamp": start_time + timedelta(seconds=10), "event_type": "news", "data": {"title": "Test Bulletin"}}
    ]
    
    manager = ReplayTimelineManager()
    manager.add_events(events)
    # Events should be sorted chronologically
    assert manager.events[0]["event_type"] == "tick"
    assert manager.events[0]["data"]["price"] == 100.1
    assert manager.events[1]["event_type"] == "news"
    assert manager.events[2]["event_type"] == "tick"

    # Get events up to +12 seconds
    ts = start_time + timedelta(seconds=12)
    ready = list(manager.get_events_up_to(ts))
    assert len(ready) == 2
    assert ready[0]["data"]["price"] == 100.1
    assert ready[1]["event_type"] == "news"

    # Verify pointer offset updated so they aren't processed again
    assert manager.pointer == 2
    
    # Seek back to +0
    manager.seek_to(start_time)
    assert manager.pointer == 0

# ---------------------------------------------------------------------------
# 3. Integration Tests for REST Endpoint Controllers
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_replay_api_sessions(client):
    mock_session = ReplaySession(
        id=uuid.uuid4(),
        workspace_id=mock_workspace_id,
        name="Integration Test Replay",
        start_time=datetime.now(timezone.utc),
        end_time=datetime.now(timezone.utc) + timedelta(hours=6),
        speed=1.5,
        status="paused",
        virtual_time=datetime.now(timezone.utc),
        additional_metadata={"symbol": "RELIANCE"},
        created_by=mock_user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        mock_res.scalars.return_value.all.return_value = [mock_session]
        mock_res.scalar_one_or_none.return_value = mock_session
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /replay/sessions
    payload = {
        "workspace_id": str(mock_workspace_id),
        "name": "Integration Test Replay",
        "start_time": datetime.now(timezone.utc).isoformat(),
        "end_time": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
        "speed": 2.5,
        "symbol": "RELIANCE"
    }
    response = client.post("/replay/sessions", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Integration Test Replay"

    # 2. Test POST /replay/sessions/{id}/clock
    control_payload = {
        "action": "play",
        "speed": 5.0
    }
    response2 = client.post(f"/replay/sessions/{mock_session.id}/clock", json=control_payload)
    assert response2.status_code == 200
    assert response2.json()["status"] == "playing"
    assert float(response2.json()["playback_speed"]) == 5.0

# ---------------------------------------------------------------------------
# 4. Checkpoints Snapshot creation, restore and branching tests
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_checkpoint_restore_and_branching(client):
    mock_cp_id = uuid.uuid4()
    mock_session_id = uuid.uuid4()
    
    mock_snapshot = SimulationStateSnapshot(
        id=mock_cp_id,
        session_id=mock_session_id,
        virtual_timestamp=datetime.now(timezone.utc),
        playback_speed=2.0,
        market_state={"price": 100.5},
        technical_analysis_state={},
        pattern_state={},
        market_regime_state={},
        news_state={},
        portfolio_state={"value": 150000},
        strategy_state={},
        alert_state={},
        session_metadata={},
        created_at=datetime.now(timezone.utc)
    )

    mock_session = ReplaySession(
        id=mock_session_id,
        workspace_id=mock_workspace_id,
        name="Snapshot Replay Session",
        start_time=datetime.now(timezone.utc),
        end_time=datetime.now(timezone.utc) + timedelta(hours=6),
        speed=1.0,
        status="paused",
        virtual_time=datetime.now(timezone.utc),
        additional_metadata={"symbol": "NIFTY"},
        created_by=mock_user_id,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    async def mock_execute(query, *args, **kwargs):
        mock_result = Mock()
        query_str = str(query)
        if "simulation_state_snapshots" in query_str or "SimulationStateSnapshot" in query_str:
            mock_result.scalar_one_or_none.return_value = mock_snapshot
        elif "replay_bookmarks" in query_str or "ReplayBookmark" in query_str:
            mock_result.scalars.return_value.all.return_value = []
        else:
            mock_result.scalar_one_or_none.return_value = mock_session
        return mock_result

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.add = Mock()

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Test Restore Checkpoint payload
    restore_response = client.post(f"/replay/checkpoints/{mock_cp_id}/restore")
    assert restore_response.status_code == 200
    assert restore_response.json()["session_id"] == str(mock_session_id)
    assert float(restore_response.json()["speed"]) == 2.0

    # 2. Test Branching Session from Checkpoint
    branch_payload = {
        "branch_name": "My branched path"
    }
    branch_response = client.post(f"/replay/checkpoints/{mock_cp_id}/branch", json=branch_payload)
    assert branch_response.status_code == 201
    assert "branch_id" in branch_response.json()
    assert branch_response.json()["name"] == "My branched path"

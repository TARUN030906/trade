import pytest
import uuid
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from core.models.chart_workspace import WorkspaceLayout, ChartDrawing, ChartAnnotation
from core.dependencies.auth import get_current_active_user

# Create a mockup user
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "testuser"
    email = "test@example.com"
    is_active = True

@pytest.fixture
def client():
    # Override current active user security dependency
    app.dependency_overrides[get_current_active_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_layouts_rest_endpoints(client):
    mock_layout = WorkspaceLayout(
        id=uuid.uuid4(),
        user_id=mock_user_id,
        workspace_id=mock_workspace_id,
        name="Test Workspace Layout",
        layout_type="dual",
        panes_config=[{"symbol": "RELIANCE", "timeframe": "1m"}],
        preferences={"theme": "dark"},
        is_active=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        mock_res.scalars.return_value.all.return_value = [mock_layout]
        mock_res.scalar_one_or_none.return_value = mock_layout
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Test GET /workspace/layouts
    response = client.get(f"/workspace/layouts?workspace_id={mock_workspace_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Test Workspace Layout"
    assert data[0]["layout_type"] == "dual"

    # 2. Test POST /workspace/layouts (save configuration)
    save_payload = {
        "id": str(mock_layout.id),
        "workspace_id": str(mock_workspace_id),
        "name": "Updated Workspace Layout",
        "layout_type": "quad",
        "panes_config": [{"symbol": "INFY", "timeframe": "5m"}],
        "preferences": {"theme": "light"},
        "is_active": True
    }
    response_post = client.post("/workspace/layouts", json=save_payload, headers={"Authorization": "Bearer tests-bypass"})
    assert response_post.status_code == 200
    data_post = response_post.json()
    assert data_post["name"] == "Updated Workspace Layout"
    assert data_post["layout_type"] == "quad"


@pytest.mark.asyncio
async def test_drawings_rest_endpoints(client):
    mock_layout_id = uuid.uuid4()
    mock_drawing = ChartDrawing(
        id=uuid.uuid4(),
        workspace_layout_id=mock_layout_id,
        symbol="RELIANCE",
        exchange="NSE",
        drawing_type="trendline",
        element_data={"points": [{"index": 10, "price": 2500.0}], "color": "#00ff00"},
        created_at=datetime.utcnow()
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        mock_res.scalars.return_value.all.return_value = [mock_drawing]
        mock_res.scalar_one_or_none.side_effect = [
            Mock(), # WorkspaceLayout match exists checking
            mock_drawing, # Binds matches delete check
            Mock() # Binds match detail layout owner check
        ]
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()
    mock_db.delete = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db

    # 1. Test GET /workspace/drawings
    response = client.get(f"/workspace/drawings?layout_id={mock_layout_id}&symbol=RELIANCE&exchange=NSE")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["drawing_type"] == "trendline"
    assert data[0]["symbol"] == "RELIANCE"

    # 2. Test POST /workspace/drawings (create)
    draw_payload = {
        "workspace_layout_id": str(mock_layout_id),
        "symbol": "RELIANCE",
        "exchange": "NSE",
        "drawing_type": "trendline",
        "element_data": {"points": [{"index": 10, "price": 2500.0}], "color": "#00ff00"}
    }
    response_post = client.post("/workspace/drawings", json=draw_payload, headers={"Authorization": "Bearer tests-bypass"})
    assert response_post.status_code == 200
    assert response_post.json()["symbol"] == "RELIANCE"

    # 3. Test DELETE /workspace/drawings/{id}
    response_delete = client.delete(f"/workspace/drawings/{mock_drawing.id}", headers={"Authorization": "Bearer tests-bypass"})
    assert response_delete.status_code == 200
    assert response_delete.json()["status"] == "deleted"

import os
os.environ["TESTING"] = "true"
import pytest
import uuid
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.collaboration import (
    CollaborationEvent,
    CollaborationComment,
    SharedResource,
    ReviewWorkflow,
    ResourceApproval,
    KnowledgeItem
)

# Mocked IDs
mock_user_id = uuid.uuid4()
mock_workspace_id = uuid.uuid4()
mock_org_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "test_collab_user"
    display_name = "Collab Tester"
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
    # Override current active user dependency
    app.dependency_overrides[get_current_user] = lambda: MockUser()
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_comments_endpoints(client):
    # Mock comment object
    comment_id = uuid.uuid4()
    mock_comment = CollaborationComment(
        id=comment_id,
        workspace_id=mock_workspace_id,
        resource_type="strategy",
        resource_id="RELIANCE_SMA",
        user_id=mock_user_id,
        content="This is a test comment",
        parent_id=None,
        is_resolved=False,
        is_pinned=False,
        additional_metadata={},
        created_at=datetime.now(timezone.utc)
    )

    # Set up mock execute return values
    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Mocking get_comments_tree query results
        mock_res.scalars.return_value.all.return_value = [mock_comment]
        mock_res.scalars.return_value.first.return_value = mock_comment
        mock_res.unique.return_value.scalars.return_value.all.return_value = [mock_comment]
        # Scalar one or none mocks
        mock_res.scalar_one_or_none.return_value = mock_comment
        # User workspace membership check simulation
        mock_res.scalar.return_value = True
        # For role check
        mock_role = Mock()
        mock_role.name = "owner"
        mock_res.first.return_value = (Mock(), mock_role)
        # Mock for select(CollaborationComment, User) in get_comments_tree
        mock_res.all.return_value = [(mock_comment, MockUser())]
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /collaboration/comments (create comment)
    payload = {
        "workspace_id": str(mock_workspace_id),
        "resource_type": "strategy",
        "resource_id": "RELIANCE_SMA",
        "content": "This is a test comment",
        "parent_id": None,
        "metadata": {}
    }
    response = client.post("/collaboration/comments", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "This is a test comment"
    assert data["resource_id"] == "RELIANCE_SMA"

    # 2. Test GET /collaboration/comments (list comments)
    response_get = client.get(f"/collaboration/comments?workspace_id={mock_workspace_id}&resource_type=strategy&resource_id=RELIANCE_SMA")
    assert response_get.status_code == 200

    # 3. Test POST /collaboration/comments/{id}/pin (pin comment)
    response_pin = client.post(f"/collaboration/comments/{comment_id}/pin", json={"is_pinned": True})
    assert response_pin.status_code == 200
    assert response_pin.json()["is_pinned"] is True

    # 4. Test POST /collaboration/comments/{id}/resolve (resolve comment)
    response_resolve = client.post(f"/collaboration/comments/{comment_id}/resolve", json={"is_resolved": True})
    assert response_resolve.status_code == 200
    assert response_resolve.json()["is_resolved"] is True


@pytest.mark.asyncio
async def test_sharing_endpoints(client):
    mock_share = SharedResource(
        id=uuid.uuid4(),
        workspace_id=mock_workspace_id,
        resource_type="strategy",
        resource_id="RELIANCE_SMA",
        shared_by=mock_user_id,
        access_level="viewer",
        visibility="workspace",
        created_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Mock check role check queries (return user permission)
        mock_role = Mock()
        mock_role.name = "administrator"
        mock_res.first.return_value = (Mock(), mock_role)
        mock_res.scalars.return_value.first.return_value = mock_share
        mock_res.scalar_one_or_none.return_value = mock_share
        mock_res.scalar.return_value = True
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    payload = {
        "workspace_id": str(mock_workspace_id),
        "resource_type": "strategy",
        "resource_id": "RELIANCE_SMA",
        "access_level": "viewer",
        "visibility": "workspace"
    }

    response = client.post("/collaboration/sharing", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["resource_id"] == "RELIANCE_SMA"
    assert data["access_level"] == "viewer"


@pytest.mark.asyncio
async def test_workflow_endpoints(client):
    workflow_id = uuid.uuid4()
    mock_wf = ReviewWorkflow(
        id=workflow_id,
        workspace_id=mock_workspace_id,
        resource_type="strategy",
        resource_id="RELIANCE_SMA",
        status="in_review",
        current_version=2,
        version_count=2,
        created_at=datetime.now(timezone.utc)
    )

    mock_approval = ResourceApproval(
        id=uuid.uuid4(),
        workflow_id=workflow_id,
        approver_id=mock_user_id,
        status="approved",
        comments="Approved tests passed",
        decided_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Mock active check queries
        mock_role = Mock()
        mock_role.name = "administrator"
        mock_res.first.return_value = (Mock(), mock_role)
        mock_res.scalars.return_value.first.return_value = mock_wf
        mock_res.unique.return_value.scalar_one_or_none.return_value = mock_wf
        mock_res.scalar_one_or_none.return_value = mock_approval
        mock_res.scalars.return_value.all.return_value = [mock_approval]
        mock_res.scalar.return_value = True
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /collaboration/workflows/submit
    submit_payload = {
        "workspace_id": str(mock_workspace_id),
        "resource_type": "strategy",
        "resource_id": "RELIANCE_SMA",
        "reviewer_ids": [str(mock_user_id)]
    }
    response_submit = client.post("/collaboration/workflows/submit", json=submit_payload)
    assert response_submit.status_code == 200
    assert response_submit.json()["status"] == "in_review"

    # 2. Test POST /collaboration/workflows/{id}/decide
    decide_payload = {
        "status": "approved",
        "comments": "Approved tests passed"
    }
    response_decide = client.post(f"/collaboration/workflows/{workflow_id}/decide", json=decide_payload)
    assert response_decide.status_code == 200
    assert response_decide.json()["status"] == "approved"


@pytest.mark.asyncio
async def test_knowledge_endpoints(client):
    mock_ki = KnowledgeItem(
        id=uuid.uuid4(),
        workspace_id=mock_workspace_id,
        created_by=mock_user_id,
        title="Test Knowledge Node",
        content="Detailed strategy templates notes.",
        category="strategy_doc",
        additional_metadata={},
        created_at=datetime.now(timezone.utc)
    )

    async def mock_execute(*args, **kwargs):
        mock_res = Mock()
        # Mock active check queries
        mock_role = Mock()
        mock_role.name = "administrator"
        mock_res.first.return_value = (Mock(), mock_role)
        mock_res.scalars.return_value.all.return_value = [mock_ki]
        mock_res.all.return_value = [(mock_ki, MockUser())]
        mock_res.scalar.return_value = True
        return mock_res

    mock_db = AsyncMock()
    mock_db.execute = mock_execute
    mock_db.commit = AsyncMock()
    mock_db.refresh = AsyncMock()

    app.dependency_overrides[get_db_session] = lambda: mock_db
    app.dependency_overrides[get_redis_client] = lambda: MockRedis()

    # 1. Test POST /collaboration/knowledge
    payload = {
        "workspace_id": str(mock_workspace_id),
        "title": "Test Knowledge Node",
        "content": "Detailed strategy templates notes.",
        "category": "strategy_doc",
        "metadata": {}
    }
    response = client.post("/collaboration/knowledge", json=payload)
    assert response.status_code == 201
    assert response.json()["title"] == "Test Knowledge Node"

    # 2. Test GET /collaboration/knowledge
    response_get = client.get(f"/collaboration/knowledge?workspace_id={mock_workspace_id}&category=strategy_doc")
    assert response_get.status_code == 200

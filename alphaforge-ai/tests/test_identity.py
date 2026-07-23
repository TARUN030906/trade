from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
import sys
import os
import pytest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from main import app
from redis_client import get_redis_client
from database import get_db_session
from core.models.foundation import User, Session, Organization, Workspace, WorkspaceMember, Role, UserPreferences
from core.routers.identity import get_current_user

# Setup simple mocked database adapter
class MockResult:
    def __init__(self, data=None):
        self._data = data or []

    def scalars(self):
        return self

    def first(self):
        return self._data[0] if self._data else None

    def all(self):
        return self._data

# Setup mock database dependency
async def mock_db_session():
    db = AsyncMock()
    
    # Defaults queries to return empty results unless overridden
    db.execute.return_value = MockResult()
    yield db

async def mock_redis_client():
    client = AsyncMock()
    client.ping.return_value = True
    yield client

app.dependency_overrides[get_db_session] = mock_db_session
app.dependency_overrides[get_redis_client] = mock_redis_client

client = TestClient(app)

def test_register_duplicate_checks():
    # Setup test DB to return an existing user to verify register duplicates validator
    async def duplicate_check_db():
        db = AsyncMock()
        mock_user = User(username="testuser", email="test@example.com", hashed_password="hashed")
        db.execute.return_value = MockResult([mock_user])
        yield db

    app.dependency_overrides[get_db_session] = duplicate_check_db
    
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secure_password_101"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()

def test_login_invalid_credentials():
    # Mock database to return empty list (user not found)
    async def empty_user_db():
        db = AsyncMock()
        db.execute.return_value = MockResult([])
        yield db

    app.dependency_overrides[get_db_session] = empty_user_db
    
    response = client.post("/auth/login", data={
        "username": "nonexistent@example.com",
        "password": "wrong_password"
    })
    assert response.status_code == 401
    assert "invalid credentials" in response.json()["detail"].lower()

def test_get_profile_requires_auth():
    # Attempting profile fetch without header credentials
    if get_current_user in app.dependency_overrides:
        del app.dependency_overrides[get_current_user]
        
    response = client.get("/profile")
    assert response.status_code == 401

def test_get_profile_success():
    # Override current user dependency injection
    mock_user = User(
        id=uuid.uuid4(),
        username="traderjoe",
        email="joe@alphaforge.ai",
        is_active=True
    )
    
    async def mock_current_user():
        return mock_user
        
    async def mock_db():
        db = AsyncMock()
        prefs = UserPreferences(theme="dark", timezone="UTC")
        db.execute.return_value = MockResult([prefs])
        yield db

    app.dependency_overrides[get_current_user] = mock_current_user
    app.dependency_overrides[get_db_session] = mock_db
    
    response = client.get("/profile")
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "traderjoe"
    assert data["preferences"]["theme"] == "dark"

def test_get_workspaces_success():
    mock_user = User(id=uuid.uuid4(), username="traderjoe", email="joe@alphaforge.ai")
    
    async def mock_current_user():
        return mock_user
        
    # Mocking standard active workspaces query results
    async def mock_db():
        db = AsyncMock()
        w = Workspace(id=uuid.uuid4(), name="Primary Workspace", organization_id=uuid.uuid4())
        db.execute.return_value = MockResult([w])
        yield db

    app.dependency_overrides[get_current_user] = mock_current_user
    app.dependency_overrides[get_db_session] = mock_db
    
    response = client.get("/workspaces")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Primary Workspace"

from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
import sys
import os

# Add api directory to import paths
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from main import app, get_redis_client
from database import get_db_session

# Mock dependencies
async def mock_db_session():
    db = AsyncMock()
    db.execute.return_value = AsyncMock()
    yield db

async def mock_redis_client():
    client = AsyncMock()
    client.ping.return_value = True
    yield client

app.dependency_overrides[get_db_session] = mock_db_session
app.dependency_overrides[get_redis_client] = mock_redis_client

client = TestClient(app)

def test_api_health_check():
    # Bypass active postgres database and redis dependencies check
    # by calling endpoints directly or checking message layout
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "AlphaForge AI Platform" in data["message"]

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["checks"]["postgres_database"] == "healthy"
    assert data["checks"]["redis_cache"] == "healthy"


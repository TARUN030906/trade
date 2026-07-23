import pytest
import uuid
from datetime import datetime
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock

# Add api directory to import paths
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from main import app
from core.database.session import get_db
from redis_client import get_redis_client

from core.services.coach.behavior_analysis import BehaviorAnalysisEngine
from core.services.coach.psychology_analysis import PsychologyAnalysisEngine
from core.services.coach.mistake_detection import MistakeDetectionEngine
from core.services.coach.learning_recommender import LearningRecommendationEngine
from core.services.coach.goal_recommender import GoalRecommendationEngine

# Mock Helpers
class MockResult:
    def __init__(self, items):
        self.items = items
    def scalars(self):
        return self
    def first(self):
        return self.items[0] if self.items else None
    def all(self):
        return self.items

@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.execute = AsyncMock()
    return db

@pytest.mark.asyncio
async def test_behavior_analysis_defaults(mock_db):
    """Test behavior analysis defaults under empty database scenarios."""
    user_id = uuid.uuid4()
    mock_db.execute.return_value = MockResult([])
    
    result = await BehaviorAnalysisEngine.analyze_behavior(mock_db, user_id)
    assert result["trading_discipline_score"] == 75.0
    assert result["risk_management_score"] == 75.0
    assert "Incipient Tracker" in result["behavioral_patterns_detected"][0]

@pytest.mark.asyncio
async def test_psychology_analysis_bias_detection(mock_db):
    """Test psychology analysis flags correct pitfalls like FOMO or Revenge Trading."""
    user_id = uuid.uuid4()
    
    # Mock journal entries with emotional trigger terms
    journal_mock = MagicMock()
    journal_mock.reason_for_entry = "I chased the stock because it was running fast which represents fomo"
    journal_mock.reason_for_exit = "Had revenge on other trade"
    journal_mock.emotional_state = "FOMO"
    journal_mock.lessons_learned = ""
    journal_mock.daily_notes = ""
    journal_mock.created_at = datetime.utcnow()
    
    mock_db.execute.return_value = MockResult([journal_mock])
    
    result = await PsychologyAnalysisEngine.analyze_psychology(mock_db, user_id)
    assert result["pitfall_counts"]["FOMO"] >= 3
    assert any(x["pitfall"] == "FOMO" for x in result["detected_pitfalls"])

def test_learning_recommender_mapping():
    """Verify learning topics prioritize correct topics depending on score profile."""
    # Weak risk score triggers risk management and options
    scores = {"risk_management_score": 60, "trading_discipline_score": 90}
    recs = LearningRecommendationEngine.recommend_learning(scores)
    assert len(recs) > 0
    assert any(c["category"] == "Risk Management" for c in recs)

@pytest.mark.asyncio
async def test_goal_recommendations(mock_db):
    """Ensure Goal recommendation engine matches gaps with new suggested goals."""
    user_id = uuid.uuid4()
    # Mock empty existing goals
    mock_db.execute.return_value = MockResult([])
    
    scores = {"risk_management_score": 50, "trading_discipline_score": 90}
    suggestions = await GoalRecommendationEngine.recommend_goals(mock_db, user_id, scores)
    
    assert len(suggestions) > 0
    assert any(s["category"] == "RISK" for s in suggestions)

# API Testing Setup
async def override_db():
    db = AsyncMock()
    db.execute = AsyncMock()
    # Return dummy objects for routers
    db.execute.return_value = MockResult([])
    yield db

async def override_redis():
    client = AsyncMock()
    client.ping.return_value = True
    yield client

app.dependency_overrides[get_db] = override_db
app.dependency_overrides[get_redis_client] = override_redis

client = TestClient(app)

def test_get_snapshot_api():
    """Test get coach snapshot API routing."""
    response = client.get("/api/coach/snapshot?user_id=00000000-0000-0000-0000-000000000001")
    assert response.status_code == 200
    data = response.json()
    assert "trading_discipline_score" in data

def test_get_journal_api():
    """Test list journals API routing."""
    response = client.get("/api/coach/journal?user_id=00000000-0000-0000-0000-000000000001")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_learning_api():
    """Test learning recommendations API routing."""
    response = client.get("/api/coach/learning?user_id=00000000-0000-0000-0000-000000000001")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

import os
os.environ["TESTING"] = "true"

import pytest
import numpy as np
import uuid
from datetime import datetime, timezone
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from main import app
from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.corporate import CorporateEventSnapshot
from core.services.corporate_engine import (
    CorporateEventNormalizer,
    CorporateEventGraph,
    EarningsManager,
    CorporateActionManager,
    OwnershipManager,
    InsiderActivityManager,
    ImpactAnalyticsEngine
)

mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "corp_admin"
    display_name = "Corporate Governor"
    email = "corp@alphaforge.ai"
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
# 1. Engine & Math Tests
# ---------------------------------------------------------------------------

def test_corporate_normalization():
    raw = {
        "company_id": "infy",
        "event_category": "earnings",
        "event_subtype": "revenue_surprise",
        "estimates": {"revenue_consensus": 4000.0, "eps_consensus": 0.40},
        "actuals": {"revenue": 4120.0, "eps": 0.44}
    }
    res = CorporateEventNormalizer.normalize(raw)
    assert res["company_id"] == "INFY"
    assert res["event_category"] == "EARNINGS"
    assert res["event_subtype"] == "REVENUE_SURPRISE"
    assert res["confidence_score"] == 1.0


def test_earnings_surprises_calculations():
    # 1. Math check
    actuals = {"revenue": 4500.0, "eps": 0.50}
    estimates = {"revenue_consensus": 4400.0, "eps_consensus": 0.40}
    surprises = EarningsManager.calculate_surprises(actuals, estimates)
    # Revenue: ((4500 - 4400) / 4400) * 100 = 2.27%
    # EPS: ((0.50 - 0.40) / 0.40) * 100 = 25.0%
    # Sur Index: (2.27 + 25.0) / 2.0 = 13.64
    assert surprises["revenue_surprise_pct"] == 2.27
    assert surprises["eps_surprise_pct"] == 25.0
    assert surprises["surprise_index"] == 13.63

    # 2. Beat rate check
    history = [
        {"eps_surprise_pct": 2.1},
        {"eps_surprise_pct": -1.2},
        {"eps_surprise_pct": 3.4}
    ]
    rate = EarningsManager.calculate_beat_rate(history)
    assert rate == 0.67


def test_corporate_actions_calculators():
    yld = CorporateActionManager.calculate_dividend_yield(2.5, 120.0)
    # 2.5 / 120 = 0.0208
    assert yld == 0.0208

    mult = CorporateActionManager.calculate_split_multiplier(1, 5)
    # 1-for-5 reverse split is 0.2 multiplier
    assert mult == 0.2


def test_ownership_and_insider_calculators():
    curr = {"promoters": 52.4, "institutional": 23.1}
    prev = {"promoters": 52.1, "institutional": 23.5}
    drift = OwnershipManager.calculate_shareholding_drift(curr, prev)
    assert drift["promoters_change"] == 0.3
    assert drift["institutional_change"] == -0.4

    filings = [
        {"shares_traded": 1000, "price": 105.0, "direction": "BUY"},
        {"shares_traded": 400, "price": 110.0, "direction": "SELL"}
    ]
    summary = InsiderActivityManager.aggregate_filings(filings)
    assert summary["total_buy_shares"] == 1000
    assert summary["total_sell_shares"] == 400
    assert summary["net_shares"] == 600
    assert summary["net_value"] == (1000 * 105.0) - (400 * 110.0)


def test_market_shock_evaluation():
    shocks = ImpactAnalyticsEngine.evaluate_market_shock(4.5, "EARNINGS")
    # gap_pct = 4.5 * 0.8 = 3.6
    # volatility_score = min(10.0, 3.0 * (1.0 + 4.5)) = min(10.0, 16.5) = 10.0
    assert shocks["gap_pct"] == 3.6
    assert shocks["volatility_score"] == 10.0


# ---------------------------------------------------------------------------
# 2. REST Router API Integration Testing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_corporate_routes(client_fixture):
    mock_snapshot = CorporateEventSnapshot(
        event_id="evt_infy_earn_q3",
        company_id="INFY",
        security_id="INFY_EQ",
        event_category="EARNINGS",
        event_subtype="REVENUE_SURPRISE",
        announcement_timestamp=datetime.now(timezone.utc),
        effective_date=datetime.now(timezone.utc),
        filing_id="FIL-101",
        raw_values={"revenue_surprise_pct": 3.42, "eps_surprise_pct": 5.1},
        estimates={"revenue_consensus": 4500.0, "eps_consensus": 0.45},
        actuals={"revenue": 4653.9, "eps": 0.47},
        surprise_metrics={"revenue_surprise_pct": 3.42, "eps_surprise_pct": 5.1, "surprise_index": 4.26},
        market_impact={"gap_pct": 1.25, "volatility_score": 7.4},
        event_status="COMPLETED",
        confidence_score=1.0,
        data_source="Test"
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

    # 1. GET /timeline
    resp = client_fixture.get("/corporate/timeline?company_id=INFY")
    assert resp.status_code == 200
    assert len(resp.json()) > 0
    assert resp.json()[0]["event_id"] == "evt_infy_earn_q3"

    # 2. GET /earnings
    resp_earn = client_fixture.get("/corporate/earnings?company_id=INFY")
    assert resp_earn.status_code == 200
    assert resp_earn.json()["company_id"] == "INFY"

    # 3. GET /actions
    resp_act = client_fixture.get("/corporate/actions?company_id=INFY")
    assert resp_act.status_code == 200
    assert len(resp_act.json()) > 0

    # 4. GET /ownership
    resp_own = client_fixture.get("/corporate/ownership?company_id=INFY")
    assert resp_own.status_code == 200
    assert resp_own.json()["company_id"] == "INFY"

    # 5. POST /ai/summary
    resp_ai = client_fixture.post("/corporate/ai/summary", json={"company_id": "INFY", "event_category": "EARNINGS"})
    assert resp_ai.status_code == 200
    assert "narrative" in resp_ai.json()

    # 6. POST /events
    payload = {
        "company_id": "INFY",
        "event_category": "EARNINGS",
        "event_subtype": "REVENUE_SURPRISE",
        "estimates": {"revenue_consensus": 4500.0, "eps_consensus": 0.45},
        "actuals": {"revenue": 4653.9, "eps": 0.47}
    }
    resp_post = client_fixture.post("/corporate/events", json=payload)
    assert resp_post.status_code == 201
    assert resp_post.json()["status"] == "published"

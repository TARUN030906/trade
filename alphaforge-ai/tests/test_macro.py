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
from core.models.macro import EconomicEventSnapshot
from core.services.macro_engine import (
    CountryManager,
    IndicatorManager,
    EventNormalizationEngine,
    MacroAnalyticsEngine,
    ImpactAnalysisEngine,
    CalendarAlertManager
)

mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "macro_governor"
    display_name = "Macro Auditor"
    email = "macro@alphaforge.ai"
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

def test_country_and_indicators():
    us = CountryManager.get_country_info("US")
    assert us is not None
    assert us["name"] == "United States"
    assert us["currency"] == "USD"

    gdp = IndicatorManager.get_indicator_info("GDP")
    assert gdp is not None
    assert gdp["importance"] == "HIGH"
    assert gdp["units"] == "YoY %"


def test_event_normalization():
    raw = {
        "event_id": "evt_raw_test_101",
        "event_type": "cpi",
        "country": "us",
        "previous_value": 3.1,
        "consensus_estimate": 3.0,
        "actual_value": 3.2,
        "data_source": "Feed Scraper test"
    }
    res = EventNormalizationEngine.normalize_release(raw)
    assert res["event_id"] == "evt_raw_test_101"
    assert res["event_type"] == "CPI"
    assert res["country"] == "United States"
    assert res["actual_value"] == 3.2
    assert res["importance_level"] == "HIGH"


def test_surprise_index_and_revisions():
    # Standardised surprise index calculations
    diff = MacroAnalyticsEngine.calculate_surprise(3.2, 3.0)
    # Fallback to (3.2 - 3.0) / 3.0 = 0.2 / 3.0 = 0.0667
    assert abs(diff - 0.0667) < 0.01

    history = [1.2, 1.5, 1.8, 1.4]
    diff_std = MacroAnalyticsEngine.calculate_surprise(1.9, 1.4, historical_values=history)
    # stddev of [1.2, 1.5, 1.8, 1.4] = 0.229
    # (1.9 - 1.4) / 0.229 = 0.5 / 0.229 = 2.18
    assert diff_std > 2.0

    rev = MacroAnalyticsEngine.generate_revision_record(3.0, 3.2, "FY25")
    assert rev["old_value"] == 3.0
    assert rev["new_value"] == 3.2
    assert rev["magnitude"] == 0.2


def test_impact_analysis_mapping():
    assets = ImpactAnalysisEngine.map_affected_assets("CPI")
    assert "Forex" in assets
    assert "Bonds" in assets

    shocks = ImpactAnalysisEngine.estimate_market_reactions(1.5, "HIGH", "CPI")
    assert shocks["volatility_score"] > 5.0
    assert shocks["forex_pips"] > 0.0
    assert shocks["equity_shock_pct"] != 0.0


# ---------------------------------------------------------------------------
# 2. REST Router API Integration Testing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_macro_routes(client_fixture):
    # Mocking Database session execute behaviors
    mock_snapshot = EconomicEventSnapshot(
        event_id="evt_us_cpi_202607",
        event_type="CPI",
        country="United States",
        region="North America",
        scheduled_timestamp=datetime.now(timezone.utc),
        release_timestamp=datetime.now(timezone.utc),
        previous_value=3.1,
        consensus_estimate=3.0,
        actual_value=3.2,
        surprise_index=0.0667,
        importance_level="HIGH",
        affected_asset_classes=["Equities", "Forex", "Bonds"],
        market_impact={"volatility_score": 8.0},
        data_source="Test Scraper",
        last_update_timestamp=datetime.now(timezone.utc)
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

    # 1. GET /calendar
    resp = client_fixture.get("/macro/calendar")
    assert resp.status_code == 200
    assert len(resp.json()) > 0
    assert resp.json()[0]["event_id"] == "evt_us_cpi_202607"

    # 2. GET /countries
    resp_countries = client_fixture.get("/macro/countries")
    assert resp_countries.status_code == 200
    assert len(resp_countries.json()) > 0
    assert resp_countries.json()[0]["code"] == "US"

    # 3. GET /impact/{event_type}
    resp_imp = client_fixture.get("/macro/impact/CPI")
    assert resp_imp.status_code == 200
    assert resp_imp.json()["event_type"] == "CPI"

    # 4. POST /ai/explain
    resp_ai = client_fixture.post("/macro/ai/explain", json={
        "event_type": "CPI", "actual_value": 3.2, "consensus_estimate": 3.0
    })
    assert resp_ai.status_code == 200
    assert "narrative_summary" in resp_ai.json()

    # 5. POST /events
    payload_evt = {
        "event_id": "evt_us_cpi_202607",
        "event_type": "CPI",
        "country": "US",
        "consensus_estimate": 3.0,
        "actual_value": 3.2,
        "previous_value": 3.1
    }
    resp_evt = client_fixture.post("/macro/events", json=payload_evt)
    assert resp_evt.status_code == 201
    assert resp_evt.json()["event_id"] == "evt_us_cpi_202607"

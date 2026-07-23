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
from core.models.fundamental import CompanyIntelligenceSnapshot
from core.services.fundamental_engine import (
    RatioCalculationEngine,
    ValuationEngine,
    GrowthAnalysisEngine,
    FundamentalScoreEngine
)

mock_user_id = uuid.uuid4()

class MockUser:
    id = mock_user_id
    username = "fundamental_expert"
    display_name = "Fundamental Analyst"
    email = "analyst@alphaforge.ai"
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
# 1. Engine Logic Tests
# ---------------------------------------------------------------------------

def test_ratio_calculations():
    inc = {
        "revenue": 1000.0, "ebitda": 300.0, "ebit": 250.0,
        "interest_expense": 50.0, "tax_expense": 40.0, "net_income": 160.0,
        "eps": 1.6, "shares_outstanding": 100.0
    }
    bal = {
        "total_assets": 2000.0, "cash_and_equivalents": 200.0, "current_assets": 800.0,
        "inventory": 200.0, "receivables": 300.0, "total_liabilities": 1000.0,
        "current_liabilities": 400.0, "total_debt": 500.0, "shareholders_equity": 1000.0,
        "retained_earnings": 400.0
    }
    cf = {
        "operating_cash_flow": 250.0, "capital_expenditures": -100.0,
        "dividend_paid": -50.0, "free_cash_flow": 150.0
    }

    ratios = RatioCalculationEngine.calculate_ratios(inc, bal, cf, 24.0) # stock_price=24.0
    assert ratios["eps"] == 1.6
    assert ratios["book_value"] == 10.0
    assert ratios["pe"] == 15.0
    # Price to book: 24.0 / 10.0 = 2.4
    assert ratios["price_to_book"] == 2.4
    # ROE: 160.0 / 1000.0 = 0.16
    assert ratios["roe"] == 0.16
    # Current Ratio: 800.0 / 400.0 = 2.0
    assert ratios["current_ratio"] == 2.0
    # Quick Ratio: (800.0 - 200.0) / 400.0 = 1.5
    assert ratios["quick_ratio"] == 1.5
    # Operating margin: 250.0 / 1000.0 = 0.25 (EBIT / Revenue)
    assert ratios["operating_margin"] == 0.25


def test_dcf_valuation_math():
    # Base params
    fcf = 100.0
    growth = 0.05
    discount = 0.10
    terminal = 0.02
    shares = 10.0
    net_debt = 100.0

    dcf = ValuationEngine.calculate_dcf_valuation(
        free_cash_flow=fcf,
        growth_rate=growth,
        discount_rate=discount,
        terminal_growth=terminal,
        projection_years=3,
        shares_outstanding=shares,
        net_debt=net_debt
    )

    # Let's verify projections:
    # Year 1: 100 * 1.05 = 105.0. PV = 105.0 / 1.10 = 95.45
    # Year 2: 105 * 1.05 = 110.25. PV = 110.25 / 1.21 = 91.12
    # Year 3: 110.25 * 1.05 = 115.76. PV = 115.76 / 1.331 = 86.97
    # Terminal Value at Yr 3 = 115.76 * 1.02 / (0.10 - 0.02) = 118.08 / 0.08 = 1476.0
    # PV of Terminal Value = 1476.0 / 1.331 = 1108.94
    assert len(dcf["projections"]) == 3
    assert dcf["projections"][0] == 105.0
    assert dcf["terminal_value"] > 1400.0
    assert dcf["enterprise_value"] > 1000.0
    assert dcf["equity_value"] > 900.0
    assert dcf["intrinsic_price"] > 0.0


def test_fundamental_scores():
    inc = {
        "revenue": 1000.0, "ebitda": 280.0, "ebit": 250.0, "eps": 1.5,
        "shares_outstanding": 100.0, "net_income": 150.0
    }
    bal = {
        "total_assets": 2000.0, "current_assets": 800.0, "current_liabilities": 400.0,
        "retained_earnings": 300.0, "total_liabilities": 1000.0, "total_debt": 500.0
    }
    prev_inc = {
        "revenue": 900.0, "ebitda": 240.0, "ebit": 210.0, "eps": 1.2,
        "shares_outstanding": 100.0, "net_income": 120.0
    }
    prev_bal = {
        "total_assets": 1800.0, "current_assets": 700.0, "current_liabilities": 380.0,
        "retained_earnings": 150.0, "total_liabilities": 900.0, "total_debt": 480.0
    }
    cf = {
        "operating_cash_flow": 220.0,
        "free_cash_flow": 120.0
    }

    z = FundamentalScoreEngine.calculate_altman_z_score(bal, inc, 30.0) # stock_price=30.0
    # X1 = (800-400)/2000 = 0.20 -> 1.2*0.2 = 0.24
    # X2 = 300/2000 = 0.15 -> 1.4*0.15 = 0.21
    # X3 = 250/2000 = 0.125 -> 3.3*0.125 = 0.4125
    # X4 = 3000/1000 = 3.0 -> 0.6*3.0 = 1.80
    # X5 = 1000/2000 = 0.50 -> 0.999*0.5 = 0.4995
    # Z = 0.24 + 0.21 + 0.4125 + 1.80 + 0.4995 = 3.162
    assert abs(z - 3.162) < 0.05

    f = FundamentalScoreEngine.calculate_piotroski_f_score(bal, inc, cf, prev_bal, prev_inc)
    assert 0 <= f <= 9


# ---------------------------------------------------------------------------
# 2. REST Router API Integration Testing
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fundamental_routes(client_fixture):
    # Mock database session query results
    mock_snapshot = CompanyIntelligenceSnapshot(
        company_id="comp_tataelxsi",
        symbol="TATAELXSI",
        exchange="NSE",
        sector="Technology",
        industry="IT Industry Services",
        reporting_period="FY2025",
        financial_statement_version="v1.0",
        valuation_metrics={"intrinsic_price": 128.5},
        growth_metrics={"revenue_growth_yoy": 0.12},
        profitability_metrics={"roe": 0.22},
        dividend_metrics={"dividend_yield": 0.015},
        fundamental_scores={"overall_rating": 4.5, "health_score": 85},
        peer_comparison_summary={"pe_percentile": 0.45},
        data_quality_score=0.98,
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

    # 1. GET /snapshot/{symbol}
    resp = client_fixture.get("/fundamental/snapshot/TATAELXSI")
    assert resp.status_code == 200
    assert resp.json()["symbol"] == "TATAELXSI"
    assert resp.json()["valuation_metrics"]["intrinsic_price"] == 128.5
    assert resp.json()["fundamental_scores"]["health_score"] == 85

    # 2. GET /ratios
    resp_ratios = client_fixture.get("/fundamental/ratios?symbol=TATAELXSI&stock_price=120.0")
    assert resp_ratios.status_code == 200
    assert "eps" in resp_ratios.json()
    assert "roe" in resp_ratios.json()

    # 3. POST /valuation/dcf
    payload_dcf = {
        "free_cash_flow": 120.0,
        "growth_rate": 0.08,
        "discount_rate": 0.10,
        "terminal_growth": 0.03,
        "shares_outstanding": 10.0,
        "net_debt": 50.0
    }
    # Wait, the ROUTER endpoint expects parameters as QUERY/PATH params, NOT body!
    # @router.post("/valuation/dcf", response_model=Dict[str, Any])
    # async def compute_custom_dcf(
    #     free_cash_flow: float,
    #     growth_rate: float,
    #     discount_rate: float,
    #     terminal_growth: float,
    #     shares_outstanding: float,
    #     net_debt: float = 0.0
    # ):
    # So we pass them as query parameters.
    resp_dcf = client_fixture.post(
        "/fundamental/valuation/dcf?"
        "free_cash_flow=120.0&"
        "growth_rate=0.08&"
        "discount_rate=0.10&"
        "terminal_growth=0.03&"
        "shares_outstanding=10.0&"
        "net_debt=50.0"
    )
    assert resp_dcf.status_code == 200
    assert "intrinsic_price" in resp_dcf.json()

    # 4. POST /snapshot
    resp_snap = client_fixture.post("/fundamental/snapshot?symbol=TATAELXSI&stock_price=120.0")
    assert resp_snap.status_code == 201
    assert resp_snap.json()["symbol"] == "TATAELXSI"

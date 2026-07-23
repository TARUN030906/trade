import pytest
import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from core.services.dashboard.kpi_aggregation import KPIAggregationEngine
from core.services.dashboard.decision_intelligence import DecisionIntelligenceEngine
from core.services.dashboard.personal_analytics import PersonalAnalyticsEngine
from core.services.dashboard.goals import GoalTrackingService
from core.services.dashboard.alerts import AlertPrioritizationEngine


@pytest.fixture
def mock_db():
    db = AsyncMock()
    return db


@pytest.mark.asyncio
async def test_kpi_aggregation_workflow(mock_db):
    """
    Verifies that the KPI aggregation engine aggregates downstream metrics,
    maps them onto a DashboardSnapshot model structure, and executes flush.
    """
    engine = KPIAggregationEngine()
    user_id = uuid.uuid4()
    
    # Patch helper methods to avoid DB/external resource dependency
    with patch.object(engine, '_fetch_portfolio_metrics', return_value={"portfolio_value": 200000.0, "daily_pnl": 5000.0, "unrealized_pnl": 8000.0}), \
         patch.object(engine, '_fetch_market_metrics', return_value={"market_summary": "BULLISH"}), \
         patch.object(engine, '_fetch_ai_metrics', return_value={"ai_confidence_score": 0.9, "recommendations": []}), \
         patch.object(engine, '_fetch_risk_metrics', return_value={"risk_score": 3.0}), \
         patch.object(engine, '_fetch_news_metrics', return_value={"sentiment_score": 0.5}), \
         patch.object(engine, '_fetch_goals_metrics', return_value=[]), \
         patch.object(engine, '_fetch_active_alerts_count', return_value=2):
        
        snapshot = await engine.aggregate_dashboard_snapshot(mock_db, user_id)
        
        assert snapshot.user_id == user_id
        assert snapshot.portfolio_value == 200000.0
        assert snapshot.daily_pnl == 5000.0
        assert snapshot.risk_score == 3.0
        assert snapshot.ai_confidence_score == 0.9
        assert snapshot.active_alerts == 2
        assert mock_db.add.called
        assert mock_db.flush.called


def test_decision_intelligence_scoring():
    """
    Verifies scoring formulas in Decision Intelligence Engine for
    risk score, health score, and various discipline metrics.
    """
    engine = DecisionIntelligenceEngine()
    
    metrics = engine.calculate_metrics(
        portfolio_value=100000.0,
        daily_pnl=1500.0,
        win_rate=0.65,
        sharpe_ratio=2.1,
        max_drawdown=0.03, # 3%
        margin_usage_pct=0.30,
        ai_agreement=0.85,
        limits_violated=0
    )
    
    assert metrics["portfolio_health_score"] >= 80
    assert metrics["risk_score"] < 5.0
    assert metrics["ai_confidence_score"] == 85
    assert metrics["trading_discipline_score"] == 100
    assert metrics["capital_allocation_score"] == 100
    assert "recs_opp_1" in [r["id"] for r in metrics["actionable_recommendations"]] or len(metrics["actionable_recommendations"]) > 0


def test_personal_analytics_ratios():
    """
    Verifies calculation of analytics ratios over mock trades.
    """
    engine = PersonalAnalyticsEngine()
    trades = [
        {"pnl": 500.0, "hold_hours": 2.0, "timestamp": 1690000000.0},
        {"pnl": -200.0, "hold_hours": 1.5, "timestamp": 1690086400.0},
        {"pnl": 300.0, "hold_hours": 4.0, "timestamp": 1690172800.0}
    ]
    
    ratios = engine.calculate_ratios(trades, initial_capital=10000.0)
    
    assert ratios["total_trades"] == 3
    assert ratios["win_rate"] == pytest.approx(0.6667, 1e-3)
    assert ratios["net_profit"] == 600.0
    assert ratios["average_holding_time_hours"] == pytest.approx(2.5)
    assert ratios["profit_factor"] == 4.0 # gross profits (800) / gross losses (200)
    assert ratios["capital_growth_pct"] == pytest.approx(0.06)


def test_goal_tracking_evaluation():
    """
    Verifies that GoalTrackingService evaluates targets against metrics
    and transitions goal statuses correctly.
    """
    service = GoalTrackingService()
    user_id = str(uuid.uuid4())
    
    # Fetch default goals
    goals = service.get_default_goals(user_id)
    assert len(goals) > 0
    
    # Evaluate goals with low win rate and high profit
    current_metrics = {
        "net_profit": 20000.0, # exceeds target 15000
        "win_rate": 0.40 # fails target 60%
    }
    
    updated = service.evaluate_goals(user_id, current_metrics)
    
    profit_goal = next(g for g in updated if g["id"] == "g_profit_target")
    win_goal = next(g for g in updated if g["id"] == "g_win_rate")
    
    assert profit_goal["status"] == "ACHIEVED"
    assert profit_goal["achieved_at"] is not None
    assert win_goal["status"] == "IN_PROGRESS"


def test_alert_prioritization():
    """
    Verifies sorting logic & prioritization buckets of AlertPrioritizationEngine.
    """
    engine = AlertPrioritizationEngine()
    alerts = [
        {"id": "1", "priority": "MEDIUM", "message": "Symbol crossover", "type": "PRICE"},
        {"id": "2", "priority": "CRITICAL", "message": "Liquidation threshold", "type": "RISK"},
        {"id": "3", "priority": "CRITICAL", "message": "Hard margin call limit", "type": "RISK"},
        {"id": "4", "priority": "INFO", "message": "News sentiment neutral", "type": "NEWS"}
    ]
    
    report = engine.prioritize_alerts(alerts)
    
    assert report["total_active_count"] == 4
    assert report["critical_count"] == 2
    assert len(report["grouped_alerts"]["CRITICAL"]) == 2
    assert len(report["grouped_alerts"]["INFO"]) == 1
    assert report["primary_alert"]["priority"] == "CRITICAL"

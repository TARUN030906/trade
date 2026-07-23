import pytest
import sys
import os
import time

# Ensure workspace packages imports can resolve correctly from tests scope
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "apps", "api"))

from core.services.alerts.models import AlertConfig, AlertOccurrence, AlertStatus, AlertPriority, ConditionEvaluationStatus
from core.services.alerts.validator import RuleValidator
from core.services.alerts.compiler import RuleCompiler
from core.services.alerts.condition_engine import ConditionEvaluationEngine
from core.services.alerts.manager import AlertManager, AlertRegistry
from core.services.alerts.screener import ScreenerService
from core.services.alerts.notifications import NotificationPublisher

def test_rule_validator():
    # Valid syntax checks
    assert RuleValidator.validate("Price > 150")[0] is True
    assert RuleValidator.validate("RSI(14) < 30 AND Volume >= 10000")[0] is True
    assert RuleValidator.validate("Price CROSSOVER EMA(50)")[0] is True
    
    # Invalid syntax/parentheses/safety check
    assert RuleValidator.validate("")[0] is False
    assert RuleValidator.validate("Price > 150 (")[0] is False
    assert RuleValidator.validate("import os; os.system('clear')")[0] is False
    assert RuleValidator.validate("Price > 150 AND UnsupportedVar == 1")[0] is False

def test_rule_compiler_and_crossovers():
    # Simple evaluations
    expr_a = "Price > 150"
    eval_a = RuleCompiler.compile(expr_a)
    assert eval_a({"price": 160}) is True
    assert eval_a({"price": 140}) is False

    # Logical connective evaluations
    expr_b = "Price > 150 AND RSI(14) < 30"
    eval_b = RuleCompiler.compile(expr_b)
    assert eval_b({"price": 165, "rsi_14": 25}) is True
    assert eval_b({"price": 165, "rsi_14": 35}) is False

    # Crossover evaluate validations
    expr_c = "Price CROSSOVER EMA_50"
    eval_c = RuleCompiler.compile(expr_c)
    
    # Trigger conditions: curr price > curr ema AND prev price <= prev ema
    assert eval_c({"price": 105, "price_prev": 98, "ema_50": 100, "ema_50_prev": 100}) is True
    assert eval_c({"price": 105, "price_prev": 102, "ema_50": 100, "ema_50_prev": 100}) is False

def test_condition_evaluation_engine():
    # Aggregated context evaluation result generator
    context = ConditionEvaluationEngine.construct_context(
        symbol="AAPL",
        timeframe="15m",
        price_feed={"close": 155.0, "price_prev": 149.0},
        ta_indicators={"rsi_14": 74.0, "ema_50": 150.0, "ema_50_prev": 150.0},
        news_sentiment={"sentiment": "bullish", "score": 0.85},
        market_regime={"regime": 1}
    )

    # Validate generated context mappings
    assert context["price"] == 155.0
    assert context["rsi_14"] == 74.0
    assert context["sentiment"] == "bullish"
    assert context["regime"] == 1

    # Run check trigger
    result = ConditionEvaluationEngine.evaluate(
        rule_id="test-rule-1",
        expression="Price > 150 AND Sentiment == 'bullish'",
        instruments=["AAPL"],
        timeframes=["15m"],
        evaluation_context=context
    )

    assert result.status == ConditionEvaluationStatus.TRIGGERED
    assert "Price > 150 AND Sentiment == 'bullish'" in result.triggered_conditions
    assert result.supporting_evidence["price"] == 155.0
    assert result.confidence == 1.0

def test_alert_manager_lifecycle():
    registry = AlertRegistry()
    manager = AlertManager(registry)

    config = AlertConfig(
        name="IV Spike Warning",
        expression="iv > 0.40",
        priority=AlertPriority.CRITICAL,
        snooze_seconds=60
    )
    registry.register(config)

    # Fetch context provider
    def context_provider(symbol, tf):
        return {"iv": 0.45, "iv_prev": 0.38}

    occurrences = manager.evaluate_active_alerts(
        instruments=["TSLA"],
        timeframes=["1d"],
        context_provider=context_provider
    )

    assert len(occurrences) == 1
    occ = occurrences[0]
    assert occ.status == AlertStatus.TRIGGERED
    assert occ.evaluation_result.priority == AlertPriority.CRITICAL

    # Process Acknowledge transitions
    acked = manager.acknowledge_alert(occ.id)
    assert acked is not None
    assert acked.status == AlertStatus.ACKNOWLEDGED
    assert acked.acknowledged_at is not None

    # Process Snooze transitions
    snoozed = manager.snooze_alert(occ.id, snooze_seconds=120)
    assert snoozed is not None
    assert snoozed.status == AlertStatus.SNOOZED
    assert snoozed.snooze_until is not None

def test_screener_built_in():
    data = [
        {"symbol": "AAPL", "close": 180.0, "open": 170.0, "change_pct": 0.05, "volume": 1000},
        {"symbol": "TSLA", "close": 240.0, "open": 250.0, "change_pct": -0.04, "volume": 2000}
    ]

    gainers = ScreenerService.run_built_in_screener("TOP_GAINERS", data)
    assert len(gainers) == 2
    assert gainers[0]["symbol"] == "AAPL"

    losers = ScreenerService.run_built_in_screener("TOP_LOSERS", data)
    assert losers[0]["symbol"] == "TSLA"

def test_notification_storm_suppression():
    publisher = NotificationPublisher(storm_limit_seconds=1.0)
    
    occ = AlertOccurrence(
        alert_config_id="config-storm-1",
        evaluation_result=ConditionEvaluationEngine.evaluate(
            rule_id="config-storm-1",
            expression="Price > 100",
            instruments=["AAPL"],
            timeframes=["1m"],
            evaluation_context={"price": 105}
        )
    )

    # First dispatch triggers successfully
    assert publisher.publish_alert(occ) is True
    # Immediate repeat dispatch gets storm blocked
    assert publisher.publish_alert(occ) is False

    # Wait for cooling off interval
    time.sleep(1.1)
    # Succeeds again
    assert publisher.publish_alert(occ) is True

import sys
import os
# Inject path to apps/api to resolve import paths cleanly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../apps/api')))

from core.services.strategy.compiler import StrategyCompiler
from core.services.strategy.validator import StrategyValidator
from core.services.strategy.ai_generator import AIStrategyGenerator
from core.services.strategy.models import (
    StrategyDefinition, IndicatorConfig, EntryRule, ExitRule, RuleConfig, ConditionExpression, ConditionOperator
)

def test_custom_formula_eval():
    import pandas as pd
    df = pd.DataFrame({
        "close": [10.0, 12.0, 15.0],
        "open": [9.0, 11.0, 14.5],
        "volume": [100.0, 200.0, 150.0]
    })
    # Formula: (close - open) / volume
    # Row 0: (10.0 - 9.0) / 100.0 = 0.01
    # Row 1: (12.0 - 11.0) / 200.0 = 0.005
    # Row 2: (15.0 - 14.5) / 150.0 = 0.00333
    series = StrategyCompiler.evaluate_custom_formula(df, "(close - open) / volume")
    import pytest
    assert pytest.approx(series.iloc[0], 0.0001) == 0.01
    assert pytest.approx(series.iloc[1], 0.0001) == 0.005

def test_circular_dependency_validator():
    # Indicator A: SMA (depends on B)
    # Indicator B: EMA (depends on A)
    strat = StrategyDefinition(
        id="broken-strat",
        name="Broken",
        description="Fails validation",
        instruments=["AAPL"],
        timeframes=["5m"],
        indicators=[
            IndicatorConfig(name="ind_a", type="CUSTOM", timeframe="5m", parameters={"formula": "ind_b + close"}),
            IndicatorConfig(name="ind_b", type="CUSTOM", timeframe="5m", parameters={"formula": "ind_a * 2"})
        ],
        entry_rules=EntryRule(rules=[
            RuleConfig(logic_gate="AND", conditions=[
                ConditionExpression(indicator_a="ind_a", operator=ConditionOperator.GT, constant_b=10.0)
            ])
        ]),
        exit_rules=ExitRule()
    )
    is_valid, err = StrategyValidator.validate(strat)
    assert is_valid is False
    assert "Circular dependency" in err

def test_look_ahead_bias_validator():
    strat = StrategyDefinition(
        id="bias-strat",
        name="Bias",
        description="Fails validation",
        instruments=["AAPL"],
        timeframes=["5m"],
        indicators=[
            IndicatorConfig(name="ind_a", type="SMA", timeframe="5m", parameters={"period": 14})
        ],
        entry_rules=EntryRule(rules=[
            RuleConfig(logic_gate="AND", conditions=[
                ConditionExpression(indicator_a="ind_a_future", operator=ConditionOperator.GT, constant_b=10.0)
            ])
        ]),
        exit_rules=ExitRule()
    )
    is_valid, err = StrategyValidator.validate(strat)
    assert is_valid is False
    assert "Look-ahead bias" in err

def test_ai_generator_parser():
    prompt = "Buy AAPL when 14-period RSI crossover 30 and stop loss of 2% and take profit of 5%"
    strategy_def = AIStrategyGenerator.parse_natural_language(prompt)
    
    assert strategy_def.instruments == ["AAPL"]
    assert len(strategy_def.indicators) > 0
    assert strategy_def.indicators[0].type == "RSI"
    assert strategy_def.exit_rules.stop_loss_pct == 0.02
    assert strategy_def.exit_rules.target_pct == 0.05
    assert strategy_def.validation_status == "VALID"

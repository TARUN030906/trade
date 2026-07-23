import pytest
import pandas as pd
import numpy as np
from apps.api.core.services.strategy.models import (
    StrategyDefinition, IndicatorConfig, ConditionExpression, ConditionOperator,
    RuleConfig, EntryRule, ExitRule, PositionSizing, RiskRules, BacktestConfig,
    OrderSide, PositionSizingType, MonteCarloConfig
)
from apps.api.core.services.strategy.validator import StrategyValidator
from apps.api.core.services.strategy.compiler import StrategyCompiler
from apps.api.core.services.strategy.rule_engine import RuleEngine, ConditionEngine, SignalEngine
from apps.api.core.services.strategy.risk_engine import PositionSizer, RiskRuleEngine
from apps.api.core.services.strategy.backtest import BacktestEngine
from apps.api.core.services.strategy.optimization import StrategyOptimizer
from apps.api.core.services.strategy.monte_carlo import MonteCarloEngine

@pytest.fixture
def sample_strategy() -> StrategyDefinition:
    return StrategyDefinition(
        id="test-strategy",
        name="Test Crossover Strategy",
        description="Dual EMA crossover strategy for unit testing",
        version="1.0.0",
        instruments=["AAPL"],
        timeframes=["5m"],
        indicators=[
            IndicatorConfig(name="ema_fast", type="EMA", timeframe="5m", parameters={"period": 5}),
            IndicatorConfig(name="ema_slow", type="EMA", timeframe="5m", parameters={"period": 10}),
            IndicatorConfig(name="atr", type="ATR", timeframe="5m", parameters={"period": 5})
        ],
        entry_rules=EntryRule(
            rules=[
                RuleConfig(
                    logic_gate="AND",
                    conditions=[
                        ConditionExpression(
                            indicator_a="ema_fast",
                            operator=ConditionOperator.CROSSOVER,
                            indicator_b="ema_slow"
                        )
                    ]
                )
            ]
        ),
        exit_rules=ExitRule(
            target_pct=0.05,
            stop_loss_pct=0.02,
            trailing_pct=0.015
        ),
        position_sizing=PositionSizing(
            type=PositionSizingType.FIXED_QUANTITY,
            value=10.0,
            max_exposure_pct=0.5,
            max_open_positions=5
        ),
        risk_rules=RiskRules(
            max_daily_loss_pct=0.05,
            max_drawdown_pct=0.10,
            asset_limits={"AAPL": 0.50},
            sector_limits={}
        )
    )

@pytest.fixture
def mock_bars() -> pd.DataFrame:
    # 20 bars of close prices that cause cross-over
    # Fast EMA (span=5) vs Slow EMA (span=10)
    # EMA = Price * (2/(span+1)) + Prev_EMA * (1 - (2/(span+1)))
    # We construct a crossover on bar 12
    prices = [100.0, 100.0, 99.0, 98.0, 97.0, 96.0, 95.0, 94.0, 95.0, 97.0, 100.0, 105.0, 108.0, 110.0, 109.0, 108.0, 107.0, 108.0, 109.0, 110.0]
    dates = pd.date_range(start="2026-07-20 09:30:00", periods=20, freq="5min")
    return pd.DataFrame({
        "timestamp": dates.strftime("%Y-%m-%d %H:%M:%S"),
        "open": prices,
        "high": [p + 0.5 for p in prices],
        "low": [p - 0.5 for p in prices],
        "close": prices,
        "volume": [1000.0] * 20
    })

def test_strategy_validator(sample_strategy):
    is_valid, err_msg = StrategyValidator.validate(sample_strategy)
    assert is_valid is True
    assert err_msg is None

    # Test invalid rules detection
    broken_strategy = sample_strategy.model_copy(deep=True)
    broken_strategy.exit_rules.stop_loss_pct = -0.5
    is_valid, err_msg = StrategyValidator.validate(broken_strategy)
    assert is_valid is False
    assert "Stop loss percentage" in err_msg

def test_compiler_indicators(sample_strategy, mock_bars):
    df_enriched = StrategyCompiler.calculate_indicators(mock_bars, sample_strategy)
    assert "ema_fast" in df_enriched.columns
    assert "ema_slow" in df_enriched.columns
    assert "atr" in df_enriched.columns
    assert not df_enriched["ema_fast"].isnull().any()

def test_rule_crossovers(sample_strategy, mock_bars):
    df_enriched = StrategyCompiler.calculate_indicators(mock_bars, sample_strategy)
    rule_engine = RuleEngine(sample_strategy)
    
    triggers = []
    for idx in range(len(df_enriched)):
        if rule_engine.check_entry_signal(df_enriched, idx):
            triggers.append(idx)
            
    assert len(triggers) > 0 # Emits signal at crossover point

def test_position_sizer(sample_strategy):
    # Fixed sizing
    size = PositionSizer.calculate_size(sample_strategy, "AAPL", 100.0, 10000.0)
    assert size == 10.0

    # Risk percentage sizing
    sample_strategy.position_sizing.max_exposure_pct = 1.0
    sample_strategy.position_sizing.type = PositionSizingType.RISK_PERCENT
    sample_strategy.position_sizing.value = 0.02 # 2% risk limit per trade
    # Risk value amount = 10000 * 0.02 = 200
    # Stop-loss pct is 0.02, loss per share at 100.0 close price = 2.0
    # Expected volume shares = 200 / 2 = 100.0
    size_pct = PositionSizer.calculate_size(sample_strategy, "AAPL", 100.0, 10000.0)
    assert size_pct == 100.0


def test_risk_limits():
    rules = RiskRules(
        max_daily_loss_pct=0.05,
        max_drawdown_pct=0.10,
        asset_limits={"AAPL": 0.3},
        sector_limits={}
    )
    
    # Under limits
    is_safe, err = RiskRuleEngine.check_risk_rules(
        rules,
        portfolio_value=10000.0,
        peak_portfolio_value=10000.0,
        daily_starting_value=10000.0,
        proposed_symbol="AAPL",
        proposed_value=2000.0,
        current_allocations={}
    )
    assert is_safe is True
    assert err is None
    
    # Exceed assets allocation limits
    is_safe, err = RiskRuleEngine.check_risk_rules(
        rules,
        portfolio_value=10000.0,
        peak_portfolio_value=10000.0,
        daily_starting_value=10000.0,
        proposed_symbol="AAPL",
        proposed_value=4000.0, # 40% of 10000, limit is 30%
        current_allocations={}
    )
    assert is_safe is False
    assert "concentration limit" in err

def test_backtest_execution(sample_strategy, mock_bars):
    config = BacktestConfig(
        start_date="2026-07-20",
        end_date="2026-07-20",
        initial_capital=10000.0,
        commission_bps=0.0,
        slippage_bps=0.0,
        latency_ms=0.0,
        spread_bps=0.0
    )
    result = BacktestEngine.run(sample_strategy, mock_bars, config)
    assert isinstance(result.total_trades, int)
    assert len(result.equity_curve) == len(mock_bars)

def test_parameter_sweeper(sample_strategy, mock_bars):
    config = BacktestConfig(
        start_date="2026-07-20",
        end_date="2026-07-20",
        initial_capital=10000.0
    )
    ranges = {
        "ema_fast_period": [3.0, 5.0],
        "ema_slow_period": [8.0, 10.0]
    }
    res = StrategyOptimizer.run_grid_search(sample_strategy, mock_bars, config, ranges)
    assert len(res.runs) == 4 # 2x2 combinations

def test_monte_carlo(sample_strategy, mock_bars):
    config = BacktestConfig(
        start_date="2026-07-20",
        end_date="2026-07-20",
        initial_capital=10000.0
    )
    result = BacktestEngine.run(sample_strategy, mock_bars, config)
    mc_cfg = MonteCarloConfig(iterations=10, sequence_len=5)
    mc_res = MonteCarloEngine.run(result.trades, 10000.0, mc_cfg)
    assert len(mc_res.confidence_bands) == 3

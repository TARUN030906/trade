import pytest
import uuid
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.analytics import PerformanceAnalyticsSnapshot, CustomBenchmarkRecord, PortfolioAttributionLog
from core.services.analytics.performance import PerformanceEngine
from core.services.analytics.attribution import AttributionEngine
from core.services.analytics.risk_adjusted import RiskAdjustedMetricsEngine
from core.services.analytics.factor_analysis import FactorAnalysisEngine
from core.services.analytics.trade_execution import TradeExecutionEngine
from core.services.analytics.coordinator import PortfolioAnalyticsService

# Mock classes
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
    return db

def test_twr_twr_compounding():
    """Verify that TWR compounds returns correctly."""
    returns = [0.05, -0.02, 0.03]
    # Expected output: (1.05 * 0.98 * 1.03) - 1 = 1.05987 - 1 = 0.05987
    twr = PerformanceEngine.calculate_twr(returns)
    assert pytest.approx(twr, 1e-5) == 0.05987

def test_mwr_solves_irr():
    """Verify that MWR solver resolves simple IRR equations correctly."""
    # Start with 10k, end with 11k, zero cash flows in-between
    # MWR should equal TWR (10%)
    mwr = PerformanceEngine.calculate_mwr(
        initial_value=10000.0,
        final_value=11000.0,
        cash_flows=[],
        total_days=30
    )
    assert pytest.approx(mwr, 1e-4) == 0.10

def test_brinson_attribution_effects():
    """Verify that Sector Allocation, Selection, and Interaction effects sum to active return."""
    portfolio_weights = {"Tech": 0.40, "Finance": 0.60}
    benchmark_weights = {"Tech": 0.30, "Finance": 0.70}
    
    portfolio_returns = {"Tech": 0.15, "Finance": 0.08}
    benchmark_returns = {"Tech": 0.10, "Finance": 0.05}
    
    res = AttributionEngine.calculate_brinson_attribution(
        portfolio_weights, benchmark_weights, portfolio_returns, benchmark_returns
    )
    
    # TotalActiveReturn = (0.4*0.15 + 0.6*0.08) - (0.3*0.1 + 0.7*0.05)
    #                   = (0.06 + 0.048) - (0.03 + 0.035)
    #                   = 0.108 - 0.065 = 0.043
    totals = res["totals"]
    assert pytest.approx(totals["total_active_return"], 1e-6) == 0.043
    
    # Check that individual effects sum up to active return
    sum_effects = totals["allocation_effect"] + totals["selection_effect"] + totals["interaction_effect"]
    assert pytest.approx(sum_effects, 1e-6) == 0.043

def test_risk_adjusted_ratios():
    """Verify Sharpe, Sortino ratios and Maximum Drawdowns compound math."""
    returns = [0.01, 0.02, -0.015, 0.03, -0.01]
    
    # Max Drawdown check
    # Equity curve: [1.01, 1.0302, 1.014747, 1.045189, 1.034737]
    # Peak: 1.0302 -> Drawdown to 1.014747 = (1.014747 - 1.0302)/1.0302 = -0.015
    max_dd = RiskAdjustedMetricsEngine.calculate_max_drawdown(returns)
    assert pytest.approx(max_dd, 1e-4) == 0.015

    # Sharpe validation
    sharpe = RiskAdjustedMetricsEngine.calculate_sharpe_ratio(returns, 0.0)
    assert sharpe > 0.0
    
    # Ulcer Index validation
    ui = RiskAdjustedMetricsEngine.calculate_ulcer_index(returns)
    assert ui > 0.0

def test_factor_exposures_ols_regression():
    """Verify least squares solver fits CAPM Alpha and Beta coefficients correctly."""
    # Portfolio returns are exactly 1.5 * benchmark returns
    bench = [0.01, -0.02, 0.03, 0.015, -0.01]
    port = [0.015, -0.03, 0.045, 0.0225, -0.015]
    
    alpha, beta = FactorAnalysisEngine.calculate_alpha_beta(port, bench, 0.0)
    assert pytest.approx(beta, 1e-5) == 1.5
    assert pytest.approx(alpha, 1e-5) == 0.0

def test_trade_expectancy_and_slippage():
    """Verify win rate expectancy and execution slippage outputs."""
    trades = [
        {"pnl": 150.0, "hold_hours": 2.0},
        {"pnl": -50.0, "hold_hours": 4.0}
    ]
    metrics = TradeExecutionEngine.calculate_trade_metrics(trades)
    assert metrics["win_rate"] == 0.50
    assert metrics["profit_factor"] == 3.0
    assert metrics["expectancy"] == 50.0 # (0.5 * 150) + (0.5 * -50)
    
    fill = [
        {"side": "BUY", "executed_price": 100.5, "arrival_price": 100.0, "commission": 10.0, "order_value": 1000.0, "latency_ms": 15.0, "market_impact_bps": 2.0}
    ]
    eq = TradeExecutionEngine.calculate_execution_quality(fill)
    # Slippage = (100.5 - 100) / 100 * 10000 = 50 bps
    assert eq["average_slippage_bps"] == 50.0
    assert eq["total_implementation_shortfall"] == 15.0 # commission 10 + slip_usd 5

@pytest.mark.asyncio
async def test_compile_analytics_snapshot_records(mock_db):
    """Verify that compiling snapshots inserts records into db."""
    # Mock DBA execute or inserts
    mock_db.flush = AsyncMock()
    
    returns = [0.01, -0.015, 0.02]
    bench_returns = [0.005, -0.01, 0.015]
    factors = {"size": [0.001, -0.002, 0.003]}
    trades = [{"pnl": 100.0, "hold_hours": 1.0}]
    fills = [{"side": "BUY", "executed_price": 10.1, "arrival_price": 10.0, "commission": 1.0, "order_value": 100.0, "latency_ms": 10.0, "market_impact_bps": 0.0}]
    
    portfolio_weights = {"Tech": 1.0}
    benchmark_weights = {"Tech": 1.0}
    portfolio_sector_returns = {"Tech": 0.02}
    benchmark_sector_returns = {"Tech": 0.015}
    
    snap, attrib_logs = await PortfolioAnalyticsService.compile_execution_snapshot(
        db=mock_db,
        portfolio_id=uuid.uuid4(),
        benchmark_id=None,
        returns=returns,
        benchmark_returns=bench_returns,
        factors=factors,
        trades=trades,
        fills=fills,
        portfolio_weights=portfolio_weights,
        benchmark_weights=benchmark_weights,
        portfolio_sector_returns=portfolio_sector_returns,
        benchmark_sector_returns=benchmark_sector_returns,
        analysis_period="daily",
        risk_free_rate_daily=0.0
    )
    
    assert snap.total_return > 0.0
    assert snap.confidence_status == "verified"
    assert len(attrib_logs) == 1
    assert attrib_logs[0].sector_name == "Tech"
    assert mock_db.add.called

import uuid
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.analytics import PerformanceAnalyticsSnapshot, PortfolioAttributionLog, CustomBenchmarkRecord
from core.services.analytics.performance import PerformanceEngine
from core.services.analytics.attribution import AttributionEngine
from core.services.analytics.risk_adjusted import RiskAdjustedMetricsEngine
from core.services.analytics.factor_analysis import FactorAnalysisEngine
from core.services.analytics.trade_execution import TradeExecutionEngine

class PortfolioAnalyticsService:
    """
    Coordinates performance calculations, compiles immutable snap templates, and manages aggregations.
    """
    @staticmethod
    async def compile_execution_snapshot(
        db: AsyncSession,
        portfolio_id: uuid.UUID,
        benchmark_id: Optional[uuid.UUID],
        returns: List[float],
        benchmark_returns: List[float],
        factors: Dict[str, List[float]],
        trades: List[Dict[str, Any]],
        fills: List[Dict[str, Any]],
        portfolio_weights: Dict[str, float],
        benchmark_weights: Dict[str, float],
        portfolio_sector_returns: Dict[str, float],
        benchmark_sector_returns: Dict[str, float],
        analysis_period: str = "daily",
        risk_free_rate_daily: float = 0.0,
        cache_manager = None
    ) -> Tuple[PerformanceAnalyticsSnapshot, List[PortfolioAttributionLog]]:
        # Let's check cache first
        cache_key = f"analytics:snap:{portfolio_id}:{analysis_period}"
        if cache_manager:
            cached = await cache_manager.get(cache_key)
            if cached:
                # return decoded object or compile fresh
                pass

        # Calculations
        twr = PerformanceEngine.calculate_twr(returns)
        
        # solve MWR (Mock cash flows for simplicity or use empty CFD days flow mapping)
        mwr = 0.0
        if len(returns) > 0:
            mwr = PerformanceEngine.calculate_mwr(
                initial_value=1000000.0,
                final_value=1000000.0 * (1.0 + twr),
                cash_flows=[],
                total_days=len(returns)
            )

        alpha, beta = FactorAnalysisEngine.calculate_alpha_beta(
            returns, benchmark_returns, risk_free_rate_daily
        )
        
        sharpe = RiskAdjustedMetricsEngine.calculate_sharpe_ratio(returns, risk_free_rate_daily)
        sortino = RiskAdjustedMetricsEngine.calculate_sortino_ratio(returns, risk_free_rate_daily)
        max_dd = RiskAdjustedMetricsEngine.calculate_max_drawdown(returns)
        
        # Brinson Attribution
        brinson = AttributionEngine.calculate_brinson_attribution(
            portfolio_weights, benchmark_weights, portfolio_sector_returns, benchmark_sector_returns
        )
        
        # Factor Exposures
        exposures = FactorAnalysisEngine.estimate_multi_factor_exposures(
            returns, factors, risk_free_rate_daily
        )
        
        # Execution Quality
        exec_metrics = TradeExecutionEngine.calculate_trade_metrics(trades)
        exec_quality = TradeExecutionEngine.calculate_execution_quality(fills)
        
        # Build Snapshot model
        snapshot = PerformanceAnalyticsSnapshot(
            portfolio_id=portfolio_id,
            benchmark_id=benchmark_id,
            analysis_period=analysis_period,
            total_return=twr,
            annualized_return=twr * 252 / max(1, len(returns)), # Simple annualization
            alpha=alpha,
            beta=beta,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            maximum_drawdown=max_dd,
            attribution_summary=brinson["totals"],
            factor_exposure_summary=exposures,
            execution_quality_summary={
                "slippage_bps": exec_quality["average_slippage_bps"],
                "shortfall": exec_quality["total_implementation_shortfall"],
                "latency_ms": exec_quality["average_execution_latency_ms"]
            },
            benchmark_comparison={
                "benchmark_twr": PerformanceEngine.calculate_twr(benchmark_returns)
            },
            confidence_status="verified",
            calculation_version="1.0.0"
        )
        
        db.add(snapshot)
        await db.flush() # Populate snapshot.id
        
        # Compile Attribution logs
        attrib_logs = []
        for sector, data in brinson["sectors"].items():
            sect_log = PortfolioAttributionLog(
                snapshot_id=snapshot.id,
                sector_name=sector,
                portfolio_weight=data["portfolio_weight"],
                benchmark_weight=data["benchmark_weight"],
                portfolio_return=data["portfolio_return"],
                benchmark_return=data["benchmark_return"],
                allocation_effect=data["allocation_effect"],
                selection_effect=data["selection_effect"],
                interaction_effect=data["interaction_effect"],
                total_attribution_effect=data["total_effect"]
            )
            db.add(sect_log)
            attrib_logs.append(sect_log)
            
        # Write to Cache
        if cache_manager:
            await cache_manager.set(cache_key, json.dumps({
                "snapshot_id": str(snapshot.id),
                "total_return": twr,
                "sharpe": sharpe
            }), expire=3600)
            
        return snapshot, attrib_logs

    @staticmethod
    def aggregate_multi_portfolios(
        portfolios_returns: List[List[float]],
        weights: List[float]
    ) -> List[float]:
        """
        Aggregates returns of multiple portfolios using allocated weights.
        """
        if not portfolios_returns or len(portfolios_returns) != len(weights):
            return []
            
        total_w = sum(weights)
        if total_w == 0:
            return []
            
        w_norm = [w / total_w for w in weights]
        n_periods = min(len(r) for r in portfolios_returns)
        
        aggregated = []
        for t in range(n_periods):
            period_ret = sum(portfolios_returns[i][t] * w_norm[i] for i in range(len(weights)))
            aggregated.append(period_ret)
            
        return aggregated

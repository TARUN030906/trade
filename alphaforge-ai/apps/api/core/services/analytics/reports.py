import logging
import time
from typing import Dict, Any, List
from core.services.analytics.engine import analytics_engine
from core.models.bi_analytics import AnalyticsSnapshotPackage

logger = logging.getLogger(__name__)

class ReportManager:
    """
    Report Manager for AlphaForge AI.
    Generates Performance, Risk, Strategy and Executive Reports.
    """

    @classmethod
    def generate_report(
        cls, 
        workspace_id: str, 
        report_type: str, 
        time_range: str = "30d"
    ) -> Dict[str, Any]:
        """
        Builds a comprehensive report package based on the latest AnalyticsSnapshot.
        """
        # Fetch the latest snapshot for the workspace
        snapshot = analytics_engine.get_latest_snapshot(
            workspace_id=workspace_id,
            snapshot_type=report_type.upper(),
            time_range=time_range
        )

        title = f"{report_type.replace('_', ' ').title()} Report"
        now = time.time()

        # Build specific sections based on report type
        sections = []
        
        if report_type.upper() in ["PERFORMANCE", "PORTFOLIO"]:
            sections.append({
                "name": "Equity Performance Summary",
                "content": f"Total Net Profit: ${snapshot.portfolio_kpis.get('net_profit', 0.0):,.2f} "
                           f"({snapshot.portfolio_kpis.get('total_return_pct', 0.0):.2%}). "
                           f"Max Drawdown observed is {snapshot.portfolio_kpis.get('max_drawdown_pct', 0.0):.2%}."
            })
            sections.append({
                "name": "Trading Statistics",
                "content": f"Win Rate: {snapshot.portfolio_kpis.get('win_rate', 0.0):.1%}, "
                           f"Profit Factor: {snapshot.portfolio_kpis.get('profit_factor', 1.0):.2f} "
                           f"across {snapshot.portfolio_kpis.get('total_trades', 0)} total trades."
            })
            
        elif report_type.upper() in ["RISK"]:
            risk_level = snapshot.risk_kpis.get("overall_risk_level", "LOW")
            sections.append({
                "name": "Risk Exposure and Limits",
                "content": f"Value at Risk (95% VaR): {snapshot.risk_kpis.get('value_at_risk_95', 0.0):.2%}. "
                           f"Active leverage leverage ratio is {snapshot.risk_kpis.get('leverage_ratio', 1.0)}x, "
                           f"and margin usage is {snapshot.risk_kpis.get('margin_usage_pct', 0.0):.2%}."
            })
            sections.append({
                "name": "Risk Rating",
                "content": f"Overall status evaluated: {risk_level}. Lim violation counters: {snapshot.risk_kpis.get('limits_violated_count', 0)}."
            })
            
        elif report_type.upper() in ["STRATEGY"]:
            sections.append({
                "name": "Strategy Performance metrics summary",
                "content": f"Active systems count: {snapshot.strategy_kpis.get('total_active_strategies', 0)}. "
                           f"Parameters optimized percentage: {snapshot.strategy_kpis.get('optimized_strategies_pct', 0.0):.0%}. "
                           f"Monte carlo pass rate: {snapshot.strategy_kpis.get('monte_carlo_pass_pct', 0.0):.0%}."
            })
            
        else: # EXECUTIVE, DAILY, WEEKLY, MONTHLY
            sections.append({
                "name": "Market & Sentiment Overview",
                "content": f"Evaluated regime: {snapshot.market_kpis.get('market_regime', 'UNKNOWN')}, "
                           f"with composite sentiment index of {snapshot.market_kpis.get('average_sentiment', 0.0):.2f}. "
                           f"Asset Volatility index: {snapshot.market_kpis.get('volatility_index', 0.0):.2%}."
            })
            sections.append({
                "name": "System Alerts summary",
                "content": f"Active trackers details: {snapshot.alert_kpis.get('active_alerts', 0)} active, "
                           f"with {snapshot.alert_kpis.get('triggered_today', 0)} conditions triggered today."
            })

        return {
            "title": title,
            "workspace_id": workspace_id,
            "report_type": report_type.upper(),
            "time_range": time_range,
            "generated_at": now,
            "sections": sections,
            "kpis": {
                "sharpe_ratio": snapshot.portfolio_kpis.get("sharpe_ratio", 0.0),
                "total_return": snapshot.portfolio_kpis.get("total_return_pct", 0.0),
                "risk_level": snapshot.risk_kpis.get("overall_risk_level", "LOW")
            },
            "snapshot_id": snapshot.snapshot_id
        }

# Global manager instance
report_manager = ReportManager()

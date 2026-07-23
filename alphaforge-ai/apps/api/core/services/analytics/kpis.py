import logging
import math
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class KPIEngine:
    """
    KPI Engine for AlphaForge AI.
    Calculates unified indicators (Portfolio, Trading, Strategy, Risk, Market) 
    using mathematical metrics formulas.
    """

    @classmethod
    def calculate_portfolio_kpis(cls, trades: List[Dict[str, Any]], initial_cash: float, current_equity: float) -> Dict[str, Any]:
        """
        Calculates Sharpe ratio, drawdowns, net profit, profit factor from trades list.
        """
        if not trades:
            return {
                "initial_cash": initial_cash,
                "current_equity": current_equity,
                "net_profit": 0.0,
                "total_return_pct": 0.0,
                "win_rate": 0.0,
                "profit_factor": 1.0,
                "max_drawdown_pct": 0.0,
                "sharpe_ratio": 0.0,
                "total_trades": 0
            }

        wins = []
        losses = []
        total_pnl = 0.0
        equity_curve = [initial_cash]
        running_equity = initial_cash

        for t in trades:
            pnl = t.get("pnl", 0.0)
            total_pnl += pnl
            running_equity += pnl
            equity_curve.append(running_equity)
            if pnl > 0:
                wins.append(pnl)
            elif pnl < 0:
                losses.append(abs(pnl))

        # Win Rate
        win_rate = len(wins) / len(trades) if trades else 0.0
        
        # Profit Factor
        gross_wins = sum(wins)
        gross_losses = sum(losses)
        profit_factor = (gross_wins / gross_losses) if gross_losses > 0 else (gross_wins if gross_wins > 0 else 1.0)

        # Drawdown calculation
        peak = initial_cash
        max_dd = 0.0
        for eq in equity_curve:
            if eq > peak:
                peak = eq
            dd = (peak - eq) / peak if peak > 0 else 0.0
            if dd > max_dd:
                max_dd = dd

        # Standard deviation of returns for Sharpe (simple estimate)
        returns = []
        for i in range(1, len(equity_curve)):
            prev = equity_curve[i - 1]
            ret = (equity_curve[i] - prev) / prev if prev > 0 else 0.0
            returns.append(ret)
        
        mean_ret = sum(returns) / len(returns) if returns else 0.0
        var_ret = sum((r - mean_ret) ** 2 for r in returns) / len(returns) if returns else 0.0
        std_ret = math.sqrt(var_ret) if var_ret > 0 else 0.001
        
        # Risk-free rate assumed 0 for simplicity, annualized Sharpe estimate
        sharpe_ratio = (mean_ret / std_ret) * math.sqrt(252) if std_ret > 0.001 else 0.0

        return {
            "initial_cash": initial_cash,
            "current_equity": current_equity,
            "net_profit": total_pnl,
            "total_return_pct": (current_equity - initial_cash) / initial_cash if initial_cash > 0 else 0.0,
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "max_drawdown_pct": max_dd,
            "sharpe_ratio": max(-5.0, min(10.0, sharpe_ratio)),
            "total_trades": len(trades)
        }

    @classmethod
    def calculate_strategy_kpis(cls, active_strategies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregates statistical overview of quantitative active models.
        """
        count = len(active_strategies)
        optimized = sum(1 for s in active_strategies if s.get("params_optimized", False))
        monte_carlo_pass = sum(1 for s in active_strategies if s.get("monte_carlo_pass_rate", 0.0) >= 0.8)

        return {
            "total_active_strategies": count,
            "optimized_strategies_pct": optimized / count if count > 0 else 0.0,
            "monte_carlo_pass_pct": monte_carlo_pass / count if count > 0 else 0.0,
            "average_win_rate": sum(s.get("historic_win_rate", 0.5) for s in active_strategies) / count if count > 0 else 0.5
        }

    @classmethod
    def calculate_risk_kpis(cls, position_risk_scores: List[float], leverage: float, margin_usage: float) -> Dict[str, Any]:
        """
        Aggregates Value at Risk (VaR) index, leverage counts, and margin configurations.
        """
        avg_risk = sum(position_risk_scores) / len(position_risk_scores) if position_risk_scores else 0.0
        var_95 = avg_risk * 1.645 # simple parametric VaR indicator estimate
        
        # Risk levels alerts classification
        risk_level = "LOW"
        if leverage > 3.0 or margin_usage > 0.7 or var_95 > 0.15:
            risk_level = "HIGH"
        elif leverage > 1.5 or margin_usage > 0.4:
            risk_level = "MODERATE"

        return {
            "value_at_risk_95": var_95,
            "leverage_ratio": leverage,
            "margin_usage_pct": margin_usage,
            "overall_risk_level": risk_level,
            "limits_violated_count": sum(1 for r in position_risk_scores if r > 0.25)
        }

    @classmethod
    def calculate_market_kpis(cls, sentiment: float, regime: str, volatility: float) -> Dict[str, Any]:
        """
        Aggregated market environment indicators.
        """
        return {
            "average_sentiment": sentiment,
            "market_regime": regime,
            "volatility_index": volatility,
            "trend_strength_adx": 28.5 if "trend" in regime.lower() or "expansion" in regime.lower() else 12.0
        }

    @classmethod
    def calculate_alert_kpis(cls, alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregated alerts counts.
        """
        active = sum(1 for a in alerts if a.get("is_active", True))
        triggered = sum(1 for a in alerts if a.get("triggered", False))

        return {
            "total_alerts": len(alerts),
            "active_alerts": active,
            "triggered_today": triggered,
            "noise_factor": triggered / active if active > 0 else 0.0
        }

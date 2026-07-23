import logging
import math
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class PersonalAnalyticsEngine:
    """
    Computes professional trade performance analytics metrics: win rate, returns,
    Sharpe Ratio, drawdown, Profit Factor, Risk/Reward ratio, holding times, and capital growth.
    """
    def calculate_ratios(
        self,
        trades: List[Dict[str, Any]],
        initial_capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Calculates all key trading ratios based on a list of executed trades.
        Each trade should be a dict of: {"pnl": float, "hold_hours": float, "timestamp": float}
        """
        if not trades:
            return {
                "win_rate": 0.0,
                "average_return": 0.0,
                "sharpe_ratio": 0.0,
                "max_drawdown": 0.0,
                "profit_factor": 0.0,
                "risk_reward_ratio": 0.0,
                "trade_frequency_days": 0.0,
                "average_holding_time_hours": 0.0,
                "capital_growth_pct": 0.0,
                "net_profit": 0.0,
                "total_trades": 0
            }

        total_trades = len(trades)
        wins = [t for t in trades if t["pnl"] > 0]
        losses = [t for t in trades if t["pnl"] < 0]
        win_count = len(wins)
        loss_count = len(losses)

        # 1. Win Rate
        win_rate = float(win_count) / total_trades

        # 2. Net profit & Capital Growth
        net_profit = sum(t["pnl"] for t in trades)
        capital_growth_pct = (net_profit / initial_capital)

        # 3. Average Return
        pnls = [t["pnl"] for t in trades]
        average_return = float(sum(pnls)) / total_trades

        # 4. Profit Factor
        gross_profits = sum(t["pnl"] for t in wins)
        gross_losses = abs(sum(t["pnl"] for t in losses))
        profit_factor = float(gross_profits) / gross_losses if gross_losses > 0 else (gross_profits if gross_profits > 0 else 1.0)

        # 5. Risk/Reward Ratio
        avg_win = float(gross_profits) / win_count if win_count > 0 else 0.0
        avg_loss = float(gross_losses) / loss_count if loss_count > 0 else 0.0
        risk_reward_ratio = avg_win / avg_loss if avg_loss > 0 else (avg_win if avg_win > 0 else 1.0)

        # 6. Holding Time
        total_hold = sum(t.get("hold_hours", 0.0) for t in trades)
        average_holding_time_hours = total_hold / total_trades

        # 7. Max Drawdown (incremental over equity curve)
        current_equity = initial_capital
        peak = initial_capital
        max_dd_val = 0.0
        
        # Sort trades by timestamp if available to build chronological equity curve
        sorted_trades = sorted(trades, key=lambda x: x.get("timestamp", 0.0))
        for t in sorted_trades:
            current_equity += t["pnl"]
            if current_equity > peak:
                peak = current_equity
            dd = (peak - current_equity) / peak if peak > 0 else 0.0
            if dd > max_dd_val:
                max_dd_val = dd

        # 8. Sharpe Ratio (approximation on daily return standard deviations if possible, or trade return variance)
        # Using trade P&L returns standard deviation:
        returns_pct = [t["pnl"] / initial_capital for t in trades]
        avg_ret_pct = sum(returns_pct) / len(returns_pct) if returns_pct else 0.0
        
        if len(returns_pct) > 1:
            variance = sum((r - avg_ret_pct) ** 2 for r in returns_pct) / (len(returns_pct) - 1)
            std_dev = math.sqrt(variance)
        else:
            std_dev = 0.0
        
        # Approximate annualized Sharpe (assume 252 trading sessions, scale up)
        risk_free_rate_approx = 0.0
        excess_return = avg_ret_pct - risk_free_rate_approx
        if std_dev > 0.0:
            sharpe_ratio = (excess_return / std_dev) * math.sqrt(252)
        else:
            sharpe_ratio = 1.0 if excess_return > 0 else 0.0

        # 9. Trade frequency days
        first_time = sorted_trades[0].get("timestamp", 0.0)
        last_time = sorted_trades[-1].get("timestamp", 0.0)
        timespan_days = (last_time - first_time) / 86400.0
        if timespan_days <= 0.0:
            timespan_days = 1.0
        trade_frequency_days = timespan_days / total_trades

        return {
            "win_rate": round(win_rate, 4),
            "average_return": round(average_return, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_dd_val, 4),
            "profit_factor": round(profit_factor, 2),
            "risk_reward_ratio": round(risk_reward_ratio, 2),
            "trade_frequency_days": round(trade_frequency_days, 2),
            "average_holding_time_hours": round(average_holding_time_hours, 2),
            "capital_growth_pct": round(capital_growth_pct, 4),
            "net_profit": round(net_profit, 2),
            "total_trades": total_trades
        }

personal_analytics_engine = PersonalAnalyticsEngine()

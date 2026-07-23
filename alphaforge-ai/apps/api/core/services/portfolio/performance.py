import numpy as np
from typing import List
from .models import PerformanceSummary

class PerformanceEngine:
    """Calculates return analytics, Sharpe/Sortino ratios, and drawdown metrics."""
    
    @staticmethod
    def calculate_sharpe_ratio(daily_returns: List[float], risk_free_rate_daily: float = 0.0001) -> float:
        """Sharpe Ratio = mean(returns - risk_free) / std(returns) * sqrt(252)."""
        if len(daily_returns) < 5:
            return 0.0
        returns_arr = np.array(daily_returns)
        excess_returns = returns_arr - risk_free_rate_daily
        mean_excess = np.mean(excess_returns)
        std_dev = np.std(returns_arr, ddof=1)
        if std_dev == 0.0:
            return 0.0
        return float((mean_excess / std_dev) * np.sqrt(252))
        
    @staticmethod
    def calculate_sortino_ratio(daily_returns: List[float], risk_free_rate_daily: float = 0.0001) -> float:
        """Sortino Ratio = mean(returns - risk_free) / downside_std(returns) * sqrt(252)."""
        if len(daily_returns) < 5:
            return 0.0
        returns_arr = np.array(daily_returns)
        excess_returns = returns_arr - risk_free_rate_daily
        mean_excess = np.mean(excess_returns)
        
        # Downside standard deviation calculates variances only for negative return bounds
        downside_returns = returns_arr[returns_arr < 0.0]
        if len(downside_returns) < 2:
            return 0.0
        downside_std = np.std(downside_returns, ddof=1)
        if downside_std == 0.0:
            return 0.0
        return float((mean_excess / downside_std) * np.sqrt(252))
        
    @staticmethod
    def calculate_max_drawdown(equity_curve: List[float]) -> float:
        """Computes Maximum Drawdown percentage from an equity curve series."""
        if len(equity_curve) < 2:
            return 0.0
        peak = equity_curve[0]
        max_dd = 0.0
        for value in equity_curve:
            if value > peak:
                peak = value
            if peak > 0.0:
                dd = (peak - value) / peak
                if dd > max_dd:
                    max_dd = dd
        return float(max_dd)
        
    @classmethod
    def generate_performance_summary(
        cls,
        equity_curve: List[float],
        daily_returns: List[float],
        trade_pnls: List[float]
    ) -> PerformanceSummary:
        """Compiles standard performance metrics summaries."""
        if not equity_curve or not daily_returns:
            return PerformanceSummary()
            
        # Returns
        current_eq = equity_curve[-1]
        start_eq = equity_curve[0]
        total_return = (current_eq - start_eq) / start_eq if start_eq > 0.0 else 0.0
        
        # CAGR (assumes days represent 1 trading calendar snapshot day)
        days = len(daily_returns)
        years = days / 252.0
        cagr_val = 0.0
        if years > 0.0 and start_eq > 0.0 and current_eq > 0.0:
            cagr_val = (current_eq / start_eq) ** (1.0 / years) - 1.0
            
        # Trade metrics
        wins = [x for x in trade_pnls if x > 0.0]
        losses = [x for x in trade_pnls if x < 0.0]
        total_trades = len(trade_pnls)
        
        win_rate = len(wins) / total_trades if total_trades > 0 else 0.0
        loss_rate = len(losses) / total_trades if total_trades > 0 else 0.0
        
        avg_win = np.mean(wins) if wins else 0.0
        avg_loss = np.mean(losses) if losses else 0.0
        
        # Profit Factor = Sum(wins) / |Sum(losses)|
        sum_wins = sum(wins)
        sum_losses = abs(sum(losses))
        profit_factor = sum_wins / sum_losses if sum_losses > 0.0 else (999.0 if sum_wins > 0 else 0.0)
        
        # Expectancy = (WinRate * AvgWin) + (LossRate * AvgLoss)
        expectancy = (win_rate * avg_win) + (loss_rate * avg_loss)
        
        # Ratios
        sharpe = cls.calculate_sharpe_ratio(daily_returns)
        sortino = cls.calculate_sortino_ratio(daily_returns)
        max_dd = cls.calculate_max_drawdown(equity_curve)
        
        # Recovery Factor = Total Return / Max Drawdown
        rec_factor = total_return / max_dd if max_dd > 0.0 else 0.0
        
        # Simulated returns (e.g. daily/monthly/annual proxies)
        daily_ret = daily_returns[-1] if daily_returns else 0.0
        monthly_ret = sum(daily_returns[-21:]) if len(daily_returns) >= 21 else total_return
        annual_ret = sum(daily_returns[-252:]) if len(daily_returns) >= 252 else total_return
        
        return PerformanceSummary(
            daily_return=float(daily_ret),
            monthly_return=float(monthly_ret),
            annual_return=float(annual_ret),
            cagr=float(cagr_val),
            win_rate=float(win_rate),
            loss_rate=float(loss_rate),
            profit_factor=float(profit_factor),
            average_win=float(avg_win),
            average_loss=float(avg_loss),
            expectancy=float(expectancy),
            sharpe_ratio=float(sharpe),
            sortino_ratio=float(sortino),
            max_drawdown=float(max_dd),
            recovery_factor=float(rec_factor)
        )

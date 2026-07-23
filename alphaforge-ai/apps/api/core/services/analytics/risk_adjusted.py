import numpy as np
from typing import List, Optional

class RiskAdjustedMetricsEngine:
    @staticmethod
    def calculate_sharpe_ratio(returns: List[float], risk_free_rate_daily: float = 0.0) -> float:
        """
        Calculates Sharpe Ratio: (Mean Return - Risk Free Rate) / Standard Deviation.
        Annualized by multiplying by sqrt(252).
        """
        if len(returns) < 2:
            return 0.0
        arr = np.array(returns)
        excess = arr - risk_free_rate_daily
        mean_excess = np.mean(excess)
        std_dev = np.std(excess, ddof=1)
        if std_dev == 0:
            return 0.0
        return float((mean_excess / std_dev) * np.sqrt(252))

    @staticmethod
    def calculate_sortino_ratio(returns: List[float], risk_free_rate_daily: float = 0.0, target_return: float = 0.0) -> float:
        """
        Calculates Sortino Ratio: (Mean Return - Risk Free Rate) / Downside Deviation.
        Downside deviation only considers returns below the target return. Annualized by sqrt(252).
        """
        if len(returns) < 2:
            return 0.0
        arr = np.array(returns)
        excess_mean = np.mean(arr) - risk_free_rate_daily
        downside_diffs = arr[arr < target_return] - target_return
        if len(downside_diffs) == 0:
            return 0.0
        downside_deviation = np.sqrt(np.mean(downside_diffs ** 2))
        if downside_deviation == 0:
            return 0.0
        return float((excess_mean / downside_deviation) * np.sqrt(252))

    @staticmethod
    def calculate_max_drawdown(returns: List[float]) -> float:
        """
        Calculates Maximum Drawdown of a cumulative equity curve series.
        """
        if not returns:
            return 0.0
        # Build equity curve
        equity_curve = np.cumprod(1.0 + np.array(returns))
        peaks = np.maximum.accumulate(equity_curve)
        drawdowns = (equity_curve - peaks) / peaks
        return float(abs(np.min(drawdowns)))

    @staticmethod
    def calculate_calmar_ratio(annualized_return: float, max_drawdown: float) -> float:
        """
        Calculates Calmar Ratio: Annualized Return / Max Drawdown.
        """
        if max_drawdown <= 0:
            return 0.0
        return float(annualized_return / max_drawdown)

    @staticmethod
    def calculate_treynor_ratio(annualized_return: float, risk_free_rate: float, beta: float) -> float:
        """
        Calculates Treynor Ratio: (Annualized Return - Risk Free Rate) / Portfolio Beta.
        """
        if beta == 0:
            return 0.0
        return float((annualized_return - risk_free_rate) / beta)

    @staticmethod
    def calculate_information_ratio(portfolio_returns: List[float], benchmark_returns: List[float]) -> float:
        """
        Calculates Information Ratio: (Mean active return) / (Standard deviation of active returns).
        Annualized by sqrt(252).
        """
        if len(portfolio_returns) != len(benchmark_returns) or len(portfolio_returns) < 2:
            return 0.0
        active_returns = np.array(portfolio_returns) - np.array(benchmark_returns)
        mean_active = np.mean(active_returns)
        tracking_error = np.std(active_returns, ddof=1)
        if tracking_error == 0:
            return 0.0
        return float((mean_active / tracking_error) * np.sqrt(252))

    @staticmethod
    def calculate_omega_ratio(returns: List[float], target_return_daily: float = 0.0) -> float:
        """
        Calculates Omega Ratio: Sum(r > target) / Sum(target - r {for r < target}).
        """
        if not returns:
            return 0.0
        arr = np.array(returns)
        gains = arr[arr > target_return_daily] - target_return_daily
        losses = target_return_daily - arr[arr < target_return_daily]
        
        sum_losses = np.sum(losses)
        if sum_losses == 0:
            return 0.0
        return float(np.sum(gains) / sum_losses)

    @staticmethod
    def calculate_ulcer_index(returns: List[float]) -> float:
        """
        Calculates Ulcer Index (UI) representing downside volatility based on depth and duration of drawdowns.
        UI = sqrt( mean( D_i^2 ) )
        """
        if not returns:
            return 0.0
        equity_curve = np.cumprod(1.0 + np.array(returns))
        peaks = np.maximum.accumulate(equity_curve)
        drawdowns_pct = (equity_curve - peaks) / peaks * 100
        return float(np.sqrt(np.mean(drawdowns_pct ** 2)))

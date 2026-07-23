import numpy as np
from typing import List, Dict, Any

class PerformanceAnalytics:
    @staticmethod
    def calculate(trades: List[Any], equity_curve: List[Dict[str, Any]], initial_capital: float) -> Dict[str, float]:
        """
        Calculates Net Profit, Win Rate, Expectancy, Sharpe, Sortino, Calmar, Profit Factor, and Ulcer Index.
        """
        total_trades = len(trades)
        net_profit = sum(t.pnl for t in trades)
        
        wins = [t for t in trades if t.pnl > 0]
        losses = [t for t in trades if t.pnl <= 0]
        
        gross_profit = sum(t.pnl for t in wins)
        gross_loss = sum(abs(t.pnl) for t in losses)
        
        win_rate = len(wins) / total_trades if total_trades > 0 else 0.0
        profit_factor = gross_profit / (gross_loss + 1e-9)
        
        avg_win = np.mean([t.pnl for t in wins]) if wins else 0.0
        avg_loss = np.mean([t.pnl for t in losses]) if losses else 0.0
        expectancy = (win_rate * avg_win) + ((1.0 - win_rate) * avg_loss)
        
        # Calculate Drawdowns
        peak = initial_capital
        drawdowns = []
        equity_values = []
        
        for eq_point in equity_curve:
            val = eq_point["equity"]
            equity_values.append(val)
            if val > peak:
                peak = val
            dd = (peak - val) / peak if peak > 0.0 else 0.0
            drawdowns.append(dd)
            
        max_drawdown = max(drawdowns) if drawdowns else 0.0
        
        # Calculate Ulcer Index
        ulcer_index = 0.0
        if drawdowns:
            ulcer_index = np.sqrt(np.mean([d**2 for d in drawdowns])) * 100
            
        # Calculate Daily Returns & Ratios (Sharpe, Sortino, Calmar)
        ratios = {"sharpe_ratio": 0.0, "sortino_ratio": 0.0, "calmar_ratio": 0.0}
        
        if len(equity_values) > 1:
            eq_arr = np.array(equity_values)
            returns = np.diff(eq_arr) / eq_arr[:-1]
            
            mean_ret = np.mean(returns)
            std_ret = np.std(returns)
            
            # Annualize assuming 5-min intervals over 252 trading days (approx 78 intervals per day)
            ann_factor = np.sqrt(252 * 78)
            
            if std_ret > 0:
                ratios["sharpe_ratio"] = float((mean_ret / std_ret) * ann_factor)
                
            downside_returns = returns[returns < 0]
            downside_std = np.std(downside_returns) if len(downside_returns) > 0 else 0.0
            if downside_std > 0:
                ratios["sortino_ratio"] = float((mean_ret / downside_std) * ann_factor)
                
            total_return = (equity_values[-1] - initial_capital) / initial_capital
            if max_drawdown > 0:
                ratios["calmar_ratio"] = float(total_return / max_drawdown)
                
        return {
            "net_profit": float(net_profit),
            "win_rate": float(win_rate),
            "profit_factor": float(profit_factor),
            "expectancy": float(expectancy),
            "max_drawdown": float(max_drawdown),
            "ulcer_index": float(ulcer_index),
            "sharpe_ratio": ratios["sharpe_ratio"],
            "sortino_ratio": ratios["sortino_ratio"],
            "calmar_ratio": ratios["calmar_ratio"]
        }

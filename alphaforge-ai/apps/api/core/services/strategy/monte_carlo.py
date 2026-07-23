import numpy as np
from typing import List, Dict, Any
from .models import TradeLog, MonteCarloConfig, MonteCarloResult

class MonteCarloEngine:
    @staticmethod
    def run(
        trades: List[TradeLog],
        initial_capital: float,
        config: MonteCarloConfig
    ) -> MonteCarloResult:
        """
        Runs Monte Carlo drawdown and return simulations by bootstrapping backtest trade outcomes.
        Returns percentile statistics and confidence path arrays.
        """
        pnl_distribution = [t.pnl for t in trades]
        
        # If no trades occurred, return zeroed results
        if not pnl_distribution:
            return MonteCarloResult(
                drawdown_p10=0.0,
                drawdown_p50=0.0,
                drawdown_p90=0.0,
                return_p10=0.0,
                return_p50=0.0,
                return_p90=0.0,
                confidence_bands=[]
            )
            
        iterations = config.iterations
        seq_len = config.sequence_len
        
        sim_drawdowns = []
        sim_returns = []
        
        # We will track 3 sample paths for confidence band visualizations (e.g. upper, median, lower)
        all_paths = []

        for _ in range(iterations):
            # Resample PnLs with replacement
            sampled_pnls = np.random.choice(pnl_distribution, size=seq_len, replace=True)
            
            # Generate simulated equity curve
            equity = initial_capital
            eq_curve = [equity]
            peak = equity
            mdd = 0.0
            
            for pnl in sampled_pnls:
                equity += pnl # simple absolute addition of PnL
                if equity < 0:
                    equity = 0.0
                eq_curve.append(equity)
                
                if equity > peak:
                    peak = equity
                dd = (peak - equity) / peak if peak > 0 else 0.0
                if dd > mdd:
                    mdd = dd
                    
            net_return = (equity - initial_capital) / initial_capital if initial_capital > 0 else 0.0
            
            sim_drawdowns.append(mdd)
            sim_returns.append(net_return)
            all_paths.append(eq_curve)
            
        # Calculate percentiles
        # For drawdowns: P90 is worst drawdown (highest), P10 is best (lowest)
        # For returns: P90 is best return, P10 is worst return
        drawdown_p10 = float(np.percentile(sim_drawdowns, 10))
        drawdown_p50 = float(np.percentile(sim_drawdowns, 50))
        drawdown_p90 = float(np.percentile(sim_drawdowns, 90))
        
        return_p10 = float(np.percentile(sim_returns, 10))
        return_p50 = float(np.percentile(sim_returns, 50))
        return_p90 = float(np.percentile(sim_returns, 90))
        
        # Sort paths by final return to extract P10, P50, P90 confidence paths
        sorted_indices = np.argsort(sim_returns)
        p10_idx = sorted_indices[int(iterations * 0.10)]
        p50_idx = sorted_indices[int(iterations * 0.50)]
        p90_idx = sorted_indices[int(iterations * 0.90)]
        
        confidence_bands = [
            {"label": "P10 (Conservative)", "path": [float(v) for v in all_paths[p10_idx]]},
            {"label": "P50 (Median)", "path": [float(v) for v in all_paths[p50_idx]]},
            {"label": "P90 (Aggressive)", "path": [float(v) for v in all_paths[p90_idx]]}
        ]
        
        return MonteCarloResult(
            drawdown_p10=drawdown_p10,
            drawdown_p50=drawdown_p50,
            drawdown_p90=drawdown_p90,
            return_p10=return_p10,
            return_p50=return_p50,
            return_p90=return_p90,
            confidence_bands=confidence_bands
        )

import itertools
import pandas as pd
from typing import Dict, List, Any
from .models import StrategyDefinition, BacktestConfig, OptimizationResult, OptimizationRow
from .backtest import BacktestEngine

class StrategyOptimizer:
    @staticmethod
    def run_grid_search(
        strategy: StrategyDefinition,
        df: pd.DataFrame,
        config: BacktestConfig,
        parameter_ranges: Dict[str, List[float]],
        sector_mapping: Dict[str, str] = None
    ) -> OptimizationResult:
        """
        Runs a grid-search parameter sweep over the specified parameter boundaries,
        executing full backtests for each combination and tabulating performance indexes.
        """
        keys = list(parameter_ranges.keys())
        values = list(parameter_ranges.values())
        
        # Build cartesian product of parameter sweep values
        combinations = list(itertools.product(*values))
        runs = []

        for comb in combinations:
            # Map combinations to parameters
            param_set = {keys[i]: comb[i] for i in range(len(keys))}
            
            # Copy strategy definition and apply experimental parameters
            strat_copy = strategy.model_copy(deep=True)
            strat_copy.parameters.update(param_set)
            
            # Run backtest
            result = BacktestEngine.run(strat_copy, df, config, sector_mapping)
            
            # Record results
            runs.append(OptimizationRow(
                parameters=param_set,
                metrics={
                    "total_trades": float(result.total_trades),
                    "win_rate": float(result.win_rate),
                    "net_profit": float(result.net_profit),
                    "max_drawdown": float(result.max_drawdown),
                    "sharpe_ratio": float(result.sharpe_ratio),
                    "profit_factor": float(result.profit_factor)
                }
            ))
            
        return OptimizationResult(
            strategy_id=strategy.id,
            runs=runs
        )

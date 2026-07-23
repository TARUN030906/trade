import numpy as np
import scipy.optimize as opt
import logging
from typing import Dict, List, Any, Optional, Tuple
import uuid

logger = logging.getLogger(__name__)

# Sector helper mapping from risk system
SYMBOL_SECTORS = {
    "AAPL": "Technology",
    "MSFT": "Technology",
    "GOOGL": "Technology",
    "AMZN": "Consumer Cyclical",
    "TSLA": "Consumer Cyclical",
    "JPM": "Financial Services",
    "V": "Financial Services",
    "NIFTY": "Indices",
    "RELIANCE": "Energy",
    "INFY": "Technology",
    "TCS": "Technology"
}

# ---------------------------------------------------------------------------
# 1. Constraint Manager
# ---------------------------------------------------------------------------
class ConstraintManager:
    @staticmethod
    def build_scipy_constraints(
        n: int,
        symbols: List[str],
        current_weights: np.ndarray,
        sector_limits: Dict[str, float],
        leverage_limit: float,
        max_turnover: float
    ) -> List[Dict[str, Any]]:
        """
        Builds constraints for scipy.optimize.minimize:
        - Full investment / Leverage: sum(w) == 1.0 (or matching leverage limits if allowed)
        - Sector limits: sum(w_i) <= limit for all i in sector
        - Turnover limit: sum(abs(w - w_current)) <= max_turnover
        """
        constraints = []

        # 1. Sum of weights must equal 1.0 (fully invested)
        constraints.append({
            "type": "eq",
            "fun": lambda w: np.sum(w) - 1.0
        })

        # 2. Sector Allocation Limits
        for sec, max_pct in sector_limits.items():
            # Find indices of assets belonging to this sector
            sec_indices = [i for i, s in enumerate(symbols) if SYMBOL_SECTORS.get(s) == sec]
            if sec_indices:
                constraints.append({
                    "type": "ineq",
                    "fun": lambda w, idxs=sec_indices, limit=max_pct: limit - np.sum(w[idxs])
                })

        # 3. Turnover constraints: sum(abs(w - w_current)) <= max_turnover
        if max_turnover < 1.0:
            # We express this as linear inequalities in scipy:
            # -sum(abs(w - w_current)) >= -max_turnover
            constraints.append({
                "type": "ineq",
                "fun": lambda w: max_turnover - np.sum(np.abs(w - current_weights))
            })

        return constraints


# ---------------------------------------------------------------------------
# 2. Core Optimization Engine
# ---------------------------------------------------------------------------
class OptimizationEngine:
    @staticmethod
    def estimate_returns_and_covariance(
        symbol_returns_history: Dict[str, List[float]]
    ) -> Tuple[List[str], np.ndarray, np.ndarray]:
        """
        Calculates expected returns (annualized) and returns covariance matrix.
        """
        symbols = list(symbol_returns_history.keys())
        if not symbols:
            return [], np.array([]), np.array([])

        min_len = min(len(symbol_returns_history[s]) for s in symbols)
        if min_len < 3:
            # Fallback uniform returns & cov
            n = len(symbols)
            return symbols, np.ones(n) * 0.10, np.eye(n) * 0.05

        # Align return matrices
        data = []
        for s in symbols:
            data.append(symbol_returns_history[s][-min_len:])
        np_data = np.array(data)

        # Calculate daily mean returns and covariance
        daily_means = np.mean(np_data, axis=1)
        daily_cov = np.cov(np_data)

        # Annualize metrics (assuming 252 trading days)
        expected_returns = daily_means * 252
        cov_matrix = daily_cov * 252

        # Ensure covariance matrix is positive semi-definite (add small diagonal ridge if needed)
        n = len(symbols)
        if cov_matrix.ndim == 2:
            cov_matrix += np.eye(n) * 1e-6
        else:
            # Handle 1D dimension covariance
            cov_matrix = np.array([[cov_matrix + 1e-6]])

        return symbols, expected_returns, cov_matrix

    @classmethod
    def optimize(
        cls,
        model_name: str,
        symbol_returns_history: Dict[str, List[float]],
        current_allocation: Dict[str, float],
        min_weight: float = 0.0,
        max_weight: float = 1.0,
        sector_limits: Optional[Dict[str, float]] = None,
        leverage_limit: float = 1.0,
        max_turnover: float = 1.0
    ) -> Dict[str, Any]:
        """
        Executes portfolio optimization solver matching objective parameter.
        Returns optimized weights map, returns, volatilities, and Sharpe ratios.
        """
        symbols, expected_returns, cov_matrix = cls.estimate_returns_and_covariance(symbol_returns_history)
        n = len(symbols)

        if n == 0:
            return {
                "weights": {},
                "expected_return": 0.0,
                "expected_volatility": 0.0,
                "sharpe_ratio": 0.0
            }

        # Initialize current weights vector
        w_current = np.zeros(n)
        for i, sym in enumerate(symbols):
            w_current[i] = current_allocation.get(sym, 0.0)
        # Normalize current weights to sum to 1.0 if not zero
        sum_curr = np.sum(w_current)
        if sum_curr > 0:
            w_current /= sum_curr
        else:
            w_current = np.ones(n) / n

        # Initial weights guess (equal allocation)
        w0 = np.ones(n) / n

        # Weight bounds
        bounds = [(min_weight, max_weight) for _ in range(n)]
        
        # Sector limits fallback
        sec_lims = sector_limits or {}

        # Build optimizer constraints list
        constraints = ConstraintManager.build_scipy_constraints(
            n=n,
            symbols=symbols,
            current_weights=w_current,
            sector_limits=sec_lims,
            leverage_limit=leverage_limit,
            max_turnover=max_turnover
        )

        try:
            # 1. Equal Weight
            if model_name == "Equal Weight":
                opt_weights = np.ones(n) / n

            # 2. Minimum Variance
            elif model_name == "Minimum Variance":
                # Minimize asset returns variance
                def min_var_obj(w):
                    return np.dot(w.T, np.dot(cov_matrix, w))

                res = opt.minimize(min_var_obj, w0, method="SLSQP", bounds=bounds, constraints=constraints)
                opt_weights = res.x if res.success else w0

            # 3. Maximum Sharpe Ratio (Using risk free rate = 4%)
            elif model_name == "Maximum Sharpe Ratio" or model_name == "Modern Portfolio Theory":
                rf = 0.04
                def neg_sharpe_obj(w):
                    r_port = np.dot(w, expected_returns)
                    vol_port = np.sqrt(np.dot(w.T, np.dot(cov_matrix, w)))
                    if vol_port <= 0:
                        return 0
                    return - (r_port - rf) / vol_port

                res = opt.minimize(neg_sharpe_obj, w0, method="SLSQP", bounds=bounds, constraints=constraints)
                opt_weights = res.x if res.success else w0

            # 4. Risk Parity
            elif model_name == "Risk Parity":
                # Minimizes the sum of squared differences of risk contributions
                def risk_parity_obj(w):
                    port_var = np.dot(w.T, np.dot(cov_matrix, w))
                    if port_var <= 0:
                        return 0
                    # Risk contribution of assets
                    marginal_contrib = np.dot(cov_matrix, w)
                    risk_contrib = w * marginal_contrib / port_var
                    target = 1.0 / n
                    return np.sum((risk_contrib - target) ** 2)

                res = opt.minimize(risk_parity_obj, w0, method="SLSQP", bounds=bounds, constraints=constraints)
                opt_weights = res.x if res.success else w0

            # 5. Maximum Diversification
            elif model_name == "Maximum Diversification":
                # Diversification Ratio = (w.T * asset_vols) / sqrt(w.T * Cov * w)
                asset_vols = np.sqrt(np.diagonal(cov_matrix))
                def neg_divers_obj(w):
                    weighted_vol = np.dot(w, asset_vols)
                    port_vol = np.sqrt(np.dot(w.T, np.dot(cov_matrix, w)))
                    if port_vol <= 0:
                        return 0
                    return - (weighted_vol / port_vol)

                res = opt.minimize(neg_divers_obj, w0, method="SLSQP", bounds=bounds, constraints=constraints)
                opt_weights = res.x if res.success else w0

            # Fallback
            else:
                opt_weights = w0

        except Exception as e:
            logger.error(f"Solver optimization error: {str(e)}. Falling back to base weights.")
            opt_weights = w0

        # Post-clean weights representation (normalize & zero off very small weights under 1e-4)
        opt_weights[opt_weights < 1e-4] = 0.0
        sum_w = np.sum(opt_weights)
        if sum_w > 0:
            opt_weights /= sum_w

        # Metrics outputs
        ret_val = float(np.dot(opt_weights, expected_returns))
        vol_val = float(np.sqrt(np.dot(opt_weights.T, np.dot(cov_matrix, opt_weights))))
        sharpe_val = float((ret_val - 0.04) / vol_val if vol_val > 0.0 else 0.0)

        # Matched list
        weights_dict = {symbols[i]: float(opt_weights[i]) for i in range(n)}

        return {
            "weights": weights_dict,
            "expected_return": ret_val,
            "expected_volatility": vol_val,
            "sharpe_ratio": sharpe_val,
            "vol_matrix": cov_matrix,
            "returns": expected_returns,
            "symbols": symbols
        }


# ---------------------------------------------------------------------------
# 3. Position Sizer & Kelly Criterion
# ---------------------------------------------------------------------------
class PositionSizer:
    @staticmethod
    def calculate_kelly_fraction(
        win_rate: float,
        win_loss_ratio: float,
        portfolio_volatility: float = 0.20
    ) -> float:
        """
        Kelly Criterion formulation: f* = (p * b - q) / b
        Where:
           p = Win Probability
           b = Odds ratio (Win size / Loss size)
           q = 1 - p
        Fraction scaled by 0.5 (Half-Kelly) for tail preservation.
        """
        if win_loss_ratio <= 0:
            return 0.0
        q = 1.0 - win_rate
        f = (win_rate * win_loss_ratio - q) / win_loss_ratio
        
        # Scale to half Kelly
        half_kelly = f * 0.5
        return float(max(0.0, min(1.0, half_kelly)))

    @staticmethod
    def calculate_volatility_based_weights(
        symbol_returns_history: Dict[str, List[float]]
    ) -> Dict[str, float]:
        """
        Volatility-based sizing: w_i proportional to 1 / std(returns_i)
        """
        weights = {}
        vols = {}
        for s, ret in symbol_returns_history.items():
            if len(ret) > 1:
                vols[s] = np.std(ret)
            else:
                vols[s] = 0.20 # default vol

        inv_sum = 0.0
        for s, v in vols.items():
            # Prevent division by zero
            safe_v = max(v, 1e-4)
            inv_sum += 1.0 / safe_v

        if inv_sum > 0:
            for s, v in vols.items():
                safe_v = max(v, 1e-4)
                weights[s] = (1.0 / safe_v) / inv_sum
        else:
            n = len(symbol_returns_history)
            for s in symbol_returns_history:
                weights[s] = 1.0 / n

        return weights


# ---------------------------------------------------------------------------
# 4. Capital Allocation Manager
# ---------------------------------------------------------------------------
class CapitalAllocationManager:
    @staticmethod
    def evaluate_capital_metrics(
        free_cash: float,
        allocated_capital: float,
        margin_required: float
    ) -> Dict[str, float]:
        """
        Evaluates current workspace cash margins, leverage limits and allocations efficiency.
        """
        total_cap = free_cash + allocated_capital
        cap_util = allocated_capital / total_cap if total_cap > 0 else 0.0
        margin_util = margin_required / total_cap if total_cap > 0 else 0.0
        
        # Sizing efficiency (Sharpe contribution relative to cash drags)
        allocated_pct = allocated_capital / total_cap if total_cap > 0 else 0.0

        return {
            "available_capital": free_cash,
            "total_capital": total_cap,
            "capital_utilization": cap_util,
            "margin_utilization": margin_util,
            "allocated_percentage": allocated_pct,
            "reserve_capital": total_cap - allocated_capital
        }


# ---------------------------------------------------------------------------
# 5. Rebalancing Engine
# ---------------------------------------------------------------------------
class RebalancingEngine:
    @staticmethod
    def generate_rebalance_orders(
        portfolio_value: float,
        current_weights: Dict[str, float],
        target_weights: Dict[str, float],
        asset_prices: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """
        Compares current weights to target weights and compiles suggested trades
        to rebalance the portfolio structure.
        """
        suggested_trades = []
        all_symbols = set(current_weights.keys()).union(target_weights.keys())

        for sym in all_symbols:
            curr_w = current_weights.get(sym, 0.0)
            targ_w = target_weights.get(sym, 0.0)
            
            w_diff = targ_w - curr_w
            # Ignore minor drifts under 0.5%
            if abs(w_diff) < 0.005:
                continue

            target_mv = target_weights.get(sym, 0.0) * portfolio_value
            current_mv = current_weights.get(sym, 0.0) * portfolio_value
            mv_diff = target_mv - current_mv

            price = asset_prices.get(sym, 100.0) # Fallback price
            qty = int(abs(mv_diff) / price)
            
            if qty > 0:
                side = "buy" if w_diff > 0 else "sell"
                suggested_trades.append({
                    "symbol": sym,
                    "side": side,
                    "qty": qty,
                    "target_weight": float(targ_w),
                    "current_weight": float(curr_w),
                    "estimated_value": float(qty * price)
                })

        return suggested_trades


# ---------------------------------------------------------------------------
# 6. Benchmark Engine
# ---------------------------------------------------------------------------
class BenchmarkEngine:
    @staticmethod
    def calculate_tracking_error(
        portfolio_returns: List[float],
        benchmark_returns: List[float]
    ) -> float:
        """
        Tracking Error = std(portfolio_returns - benchmark_returns) * sqrt(252)
        """
        n = min(len(portfolio_returns), len(benchmark_returns))
        if n < 3:
            return 0.0

        p_ret = np.array(portfolio_returns[-n:])
        b_ret = np.array(benchmark_returns[-n:])

        excess_returns = p_ret - b_ret
        daily_te = np.std(excess_returns, ddof=1)
        annualized_te = daily_te * np.sqrt(252)
        return float(annualized_te)

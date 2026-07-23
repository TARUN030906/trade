import numpy as np
from typing import List, Dict, Tuple

class FactorAnalysisEngine:
    @staticmethod
    def calculate_alpha_beta(
        portfolio_returns: List[float],
        benchmark_returns: List[float],
        risk_free_rate_daily: float = 0.0
    ) -> Tuple[float, float]:
        """
        Calculates CAPM Alpha and Beta via Ordinary Least Squares (OLS) regression:
        (R_p - R_f) = Alpha + Beta * (R_b - R_f)
        Returns: (Alpha annualized, Beta)
        """
        if len(portfolio_returns) != len(benchmark_returns) or len(portfolio_returns) < 3:
            return 0.0, 1.0
            
        y = np.array(portfolio_returns) - risk_free_rate_daily
        x = np.array(benchmark_returns) - risk_free_rate_daily
        
        # Add constant column for Alpha intercept
        A = np.vstack([x, np.ones(len(x))]).T
        beta, alpha_daily = np.linalg.lstsq(A, y, rcond=None)[0]
        
        # Annualized Alpha (daily alpha * 252)
        alpha_annualized = alpha_daily * 252
        return float(alpha_annualized), float(beta)

    @staticmethod
    def estimate_multi_factor_exposures(
        portfolio_returns: List[float],
        factor_returns: Dict[str, List[float]], # e.g. {"size": [...], "value": [...], "momentum": [...]}
        risk_free_rate_daily: float = 0.0
    ) -> Dict[str, float]:
        """
        Performs multi-linear OLS regression to calculate factor exposures (betas).
        (R_p - R_f) = Intercept + Beta_1 * F_1 + Beta_2 * F_2 + ...
        """
        n = len(portfolio_returns)
        if n < 5 or not factor_returns:
            return {f: 0.0 for f in factor_returns}
            
        y = np.array(portfolio_returns) - risk_free_rate_daily
        
        factor_keys = list(factor_returns.keys())
        X_matrix = []
        for key in factor_keys:
            if len(factor_returns[key]) != n:
                # Pad or fail gracefully
                return {f: 0.0 for f in factor_returns}
            X_matrix.append(factor_returns[key])
            
        # Add intercept column
        X_matrix.append(np.ones(n))
        X = np.column_stack(X_matrix)
        
        try:
            coefficients = np.linalg.lstsq(X, y, rcond=None)[0]
            # Map back coefficients
            exposures = {}
            for i, key in enumerate(factor_keys):
                exposures[key] = float(coefficients[i])
            exposures["alpha"] = float(coefficients[-1] * 252) # Include intercept as annualized residual alpha
            return exposures
        except Exception:
            return {f: 0.0 for f in factor_returns}

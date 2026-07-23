import numpy as np
from typing import Dict, List, Optional
from .models import PositionState, RiskSummary, AssetType

# Simple static sector mapping map for simulation purposes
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

class RiskAnalyticsEngine:
    """Calculates Value at Risk, volatility, allocations, and asset concentrations."""
    
    @staticmethod
    def calculate_var_95(daily_returns: List[float], portfolio_value: float) -> float:
        """Computes Historical 95% Value at Risk (VaR)."""
        if len(daily_returns) < 5:
            return 0.0
        # Sort returns ascendingly
        sorted_returns = sorted(daily_returns)
        # Find 5th percentile index
        percentile_idx = int(0.05 * len(sorted_returns))
        var_return = sorted_returns[percentile_idx]
        # VaR is represented as a positive absolute dollar value loss limit
        return max(0.0, -var_return * portfolio_value)
        
    @staticmethod
    def calculate_volatility_30d(daily_returns: List[float]) -> float:
        """Computes standard deviation of daily returns (annualized)."""
        if len(daily_returns) < 2:
            return 0.0
        sample = daily_returns[-30:] if len(daily_returns) > 30 else daily_returns
        daily_vol = np.std(sample, ddof=1)
        # Annualized volatility = daily_vol * sqrt(252 trading days)
        return float(daily_vol * np.sqrt(252))
        
    @classmethod
    def generate_risk_summary(
        cls,
        positions: Dict[str, PositionState],
        cash: float,
        daily_returns_history: List[float],
        benchmark_returns: Optional[List[float]] = None
    ) -> RiskSummary:
        """Compiles a complete risk report snapshot."""
        total_market_val = sum(pos.market_value for pos in positions.values())
        portfolio_value = total_market_val + cash
        
        if portfolio_value <= 0.0:
            return RiskSummary()
            
        # 1. Calculate Concentration Risks
        concentration: Dict[str, float] = {}
        for symbol, pos in positions.items():
            concentration[symbol] = pos.market_value / portfolio_value
        concentration["CASH"] = cash / portfolio_value
        
        # 2. Sector Concentrations
        sectors: Dict[str, float] = {}
        for symbol, pos in positions.items():
            sec = SYMBOL_SECTORS.get(symbol, "Other")
            sectors[sec] = sectors.get(sec, 0.0) + pos.market_value
        sectors["CASH"] = cash
        
        # Convert sector dollar allocations to percentages
        sector_alloc = {sec: val / portfolio_value for sec, val in sectors.items()}
        
        # 3. Calculate VaR and Volatility
        var_val = cls.calculate_var_95(daily_returns_history, portfolio_value)
        vol_val = cls.calculate_volatility_30d(daily_returns_history)
        
        # 4. Calculate Beta (Benchmark covariance calculation)
        beta_val = 1.0
        if benchmark_returns and daily_returns_history and len(daily_returns_history) == len(benchmark_returns) and len(daily_returns_history) > 2:
            cov = np.cov(daily_returns_history, benchmark_returns)[0][1]
            var_bench = np.var(benchmark_returns, ddof=1)
            if var_bench > 0.0:
                beta_val = float(cov / var_bench)
                
        return RiskSummary(
            var_95=var_val,
            volatility_30d=vol_val,
            beta=beta_val,
            concentration_risk=concentration,
            sector_concentrations=sector_alloc
        )

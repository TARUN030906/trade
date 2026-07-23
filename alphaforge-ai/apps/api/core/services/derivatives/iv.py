import numpy as np
import scipy.stats as si
import logging
from typing import List, Dict, Any, Tuple
from core.services.derivatives.greeks import calculate_greeks

logger = logging.getLogger(__name__)

def bs_price(spot: float, strike: float, T: float, sigma: float, r: float, option_type: str) -> float:
    """Computes basic Black-Scholes price."""
    if T <= 0:
        return max(spot - strike, 0.0) if option_type.upper() == "CALL" else max(strike - spot, 0.0)
    
    d1 = (np.log(spot / strike) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type.upper() == "CALL":
        return spot * si.norm.cdf(d1) - strike * np.exp(-r * T) * si.norm.cdf(d2)
    else:
        return strike * np.exp(-r * T) * si.norm.cdf(-d2) - spot * si.norm.cdf(-d1)

def solve_iv(
    spot: float,
    strike: float,
    dte: float,
    market_price: float,
    r: float = 0.05,
    option_type: str = "CALL",
    max_iterations: int = 100,
    tolerance: float = 1e-4
) -> float:
    """
    Finds Implied Volatility using Newton-Raphson with bracketed Bisection fallback.
    """
    if dte <= 0 or market_price <= 0:
        return 0.0
        
    T = dte / 365.0
    
    # 1. Newton-Raphson Method
    # Initial guess (corresponds to standard 20% annual volatility)
    sigma = 0.20
    
    for _ in range(max_iterations):
        # Calculate BS option price at current guess
        price = bs_price(spot, strike, T, sigma, r, option_type)
        diff = price - market_price
        
        if abs(diff) < tolerance:
            return float(sigma)
            
        # Derivative is Vega (scaled back to raw units)
        d1 = (np.log(spot / strike) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        vega = spot * si.norm.pdf(d1) * np.sqrt(T)
        
        if abs(vega) < 1e-6:
            # Diverged or vega too small, exit loop to try Bisection
            break
            
        sigma_new = sigma - diff / vega
        
        # Guard against zero or outrageously high IVs in iterations
        if sigma_new <= 0.0 or sigma_new > 8.0:
            break
            
        if abs(sigma_new - sigma) < tolerance:
            return float(sigma_new)
            
        sigma = sigma_new

    # 2. Bisection Fallback Method (robust bracket solver)
    low_sigma = 0.001
    high_sigma = 8.0
    
    # Evaluate signs
    low_price = bs_price(spot, strike, T, low_sigma, r, option_type)
    high_price = bs_price(spot, strike, T, high_sigma, r, option_type)
    
    # If the target price lies outside the boundaries, clamp to boundary
    if market_price <= low_price:
        return low_sigma
    if market_price >= high_price:
        return high_sigma
        
    for _ in range(max_iterations):
        mid_sigma = 0.5 * (low_sigma + high_sigma)
        mid_price = bs_price(spot, strike, T, mid_sigma, r, option_type)
        diff = mid_price - market_price
        
        if abs(diff) < tolerance or (high_sigma - low_sigma) < tolerance:
            return float(mid_sigma)
            
        if diff > 0:
            high_sigma = mid_sigma
        else:
            low_sigma = mid_sigma
            
    return float(0.5 * (low_sigma + high_sigma))

def calculate_iv_rank(current_iv: float, iv_history: List[float]) -> float:
    """Calculates IV Rank between 0.0 and 1.0 (percent scale)."""
    if not iv_history:
        return 0.5
    min_iv = min(iv_history)
    max_iv = max(iv_history)
    denom = max_iv - min_iv
    if denom < 1e-6:
        return 0.5
    return float(np.clip((current_iv - min_iv) / denom, 0.0, 1.0))

def calculate_iv_percentile(current_iv: float, iv_history: List[float]) -> float:
    """Calculates IV Percentile between 0.0 and 1.0."""
    if not iv_history:
        return 0.5
    count = sum(1 for past_iv in iv_history if past_iv < current_iv)
    return float(count / len(iv_history))

def calculate_smile_skew(strikes_ivs: List[Tuple[float, float]], spot_price: float) -> Dict[str, Any]:
    """
    Computes IV Smile curve characteristics and Skew slope.
    Skew: OTM Put IV (strikes < spot) vs OTM Call IV (strikes > spot).
    """
    if not strikes_ivs:
        return {"smile": [], "skew_slope": 0.0}
        
    # Sort by strike ascending
    strikes_ivs = sorted(strikes_ivs, key=lambda x: x[0])
    
    # Calculate Skew slope (simple linear slope of IV vs Strike)
    strikes = [x[0] for x in strikes_ivs]
    ivs = [x[1] for x in strikes_ivs]
    
    skew_slope = 0.0
    if len(strikes) > 1:
        slope, _ = np.polyfit(strikes, ivs, 1)
        skew_slope = float(slope)
        
    return {
        "smile": [{"strike": s, "iv": iv} for s, iv in strikes_ivs],
        "skew_slope": skew_slope
    }

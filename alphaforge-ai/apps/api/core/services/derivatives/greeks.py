import numpy as np
import scipy.stats as si
import logging
from typing import Tuple, Dict, Any

logger = logging.getLogger(__name__)

def calculate_greeks(
    spot: float,
    strike: float,
    dte: float,
    iv: float,
    r: float = 0.05,
    option_type: str = "CALL"
) -> Dict[str, float]:
    """
    Computes pricing and 1st/2nd order Greeks for call and put options.
    Units:
      - dte: Days to Expiry (e.g. 30.0). Will map internally to fraction of years (T = dte / 365.0).
      - iv: Implied Volatility (e.g. 0.20 for 20%).
      - r: Risk-free rate (e.g. 0.05 for 5%).
    """
    # Guard against invalid inputs
    default_greeks = {
        "price": 0.0, "delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0, "rho": 0.0,
        "charm": 0.0, "vanna": 0.0, "vomma": 0.0, "color": 0.0, "speed": 0.0
    }
    
    if dte <= 0:
        # Zero days to expiry: return expiration payoffs
        payoff = max(spot - strike, 0.0) if option_type.upper() == "CALL" else max(strike - spot, 0.0)
        default_greeks["price"] = payoff
        # Approximate Delta
        if spot > strike:
            default_greeks["delta"] = 1.0 if option_type.upper() == "CALL" else 0.0
        elif spot < strike:
            default_greeks["delta"] = 0.0 if option_type.upper() == "CALL" else -1.0
        return default_greeks

    T = dte / 365.0
    sig = max(iv, 1e-4) # Guard against zero IV dividing errors
    
    try:
        d1 = (np.log(spot / strike) + (r + 0.5 * sig ** 2) * T) / (sig * np.sqrt(T))
        d2 = d1 - sig * np.sqrt(T)
        
        # Cumulative and probability densities
        N_d1 = si.norm.cdf(d1)
        N_d2 = si.norm.cdf(d2)
        n_d1 = si.norm.pdf(d1)
        
        N_neg_d1 = si.norm.cdf(-d1)
        N_neg_d2 = si.norm.cdf(-d2)
        
        # Exponentials
        ert = np.exp(-r * T)
        
        greeks = {}
        is_call = option_type.upper() == "CALL"
        
        # 1. Price
        if is_call:
            greeks["price"] = spot * N_d1 - strike * ert * N_d2
        else:
            greeks["price"] = strike * ert * N_neg_d2 - spot * N_neg_d1
            
        # 2. Delta
        delta_call = N_d1
        greeks["delta"] = delta_call if is_call else delta_call - 1.0
        
        # 3. Gamma
        greeks["gamma"] = n_d1 / (spot * sig * np.sqrt(T))
        
        # 4. Vega (Vega is standard per 1% change)
        vega_raw = spot * n_d1 * np.sqrt(T)
        greeks["vega"] = vega_raw / 100.0  # Scale by 1% volatility change
        
        # 5. Theta (Scaled by 365 to represent daily decay)
        theta_common = -(spot * n_d1 * sig) / (2.0 * np.sqrt(T))
        if is_call:
            theta_raw = theta_common - r * strike * ert * N_d2
        else:
            theta_raw = theta_common + r * strike * ert * N_neg_d2
        greeks["theta"] = theta_raw / 365.0 # Daily Theta change
        
        # 6. Rho (Scaled by 100 to represent 1% rate change)
        if is_call:
            rho_raw = strike * T * ert * N_d2
        else:
            rho_raw = -strike * T * ert * N_neg_d2
        greeks["rho"] = rho_raw / 100.0
        
        # 7. Charm (scaled to represent daily delta decay w.r.t time)
        # (also known as delta-decay or delta-bleed)
        charm_raw = -n_d1 * (r / (sig * np.sqrt(T)) - d2 / (2.0 * T))
        # Note: Charm call/put signs align since delta of puts is delta_call - 1, and time decay narrows it toward 0
        greeks["charm"] = charm_raw / 365.0
        
        # 8. Vanna (sensitivity of Vega w.r.t Spot or Delta w.r.t Volatility)
        # Scaled by 100 for 1% volatility change
        vanna_raw = -n_d1 * d2 / sig
        greeks["vanna"] = vanna_raw / 100.0
        
        # 9. Vomma (Volga) (speed of vega w.r.t volatility change)
        # Scaled by 10000 for 1% iv squared
        vomma_raw = vega_raw * d1 * d2 / sig
        greeks["vomma"] = vomma_raw / 10000.0
        
        # 10. Speed (Gamma change w.r.t Spot change)
        greeks["speed"] = - (greeks["gamma"] / spot) * (d1 / (sig * np.sqrt(T)) + 1.0)
        
        # 11. Color (Gamma decay w.r.t time)
        # Scaled by 365 to represent daily color decay
        color_raw = - (n_d1 / (2.0 * spot * T * sig * np.sqrt(T))) * (1.0 + d1 * d2 * (r + 0.5 * sig**2) / (sig * np.sqrt(T)))
        greeks["color"] = color_raw / 365.0
        
        # Clean up any NaNs or Infinities
        for key in greeks:
            if np.isnan(greeks[key]) or np.isinf(greeks[key]):
                greeks[key] = 0.0
                
        return greeks

    except Exception as e:
        logger.warning(f"Error evaluating Black-Scholes pricing / greeks math: {e}")
        return default_greeks

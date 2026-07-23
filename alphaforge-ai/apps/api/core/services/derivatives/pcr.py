from typing import List, Dict, Any
from core.services.derivatives.models import OptionChainItem

def calculate_pcr(option_chain: List[OptionChainItem]) -> float:
    """
    Computes overall Put/Call Open Interest Ratio for the option chain.
    """
    total_call_oi = 0
    total_put_oi = 0
    
    for item in option_chain:
        if item.call:
            total_call_oi += item.call.open_interest
        if item.put:
            total_put_oi += item.put.open_interest
            
    if total_call_oi == 0:
        return 1.0 if total_put_oi > 0 else 0.0
        
    return float(total_put_oi / total_call_oi)

def calculate_strike_wise_pcr(option_chain: List[OptionChainItem]) -> Dict[float, float]:
    """Generates strike-wise Put/Call open interest ratios."""
    strike_pcr = {}
    for item in option_chain:
        call_oi = item.call.open_interest if item.call else 0
        put_oi = item.put.open_interest if item.put else 0
        
        if call_oi == 0:
            strike_pcr[item.strike] = 1.0 if put_oi > 0 else 0.0
        else:
            strike_pcr[item.strike] = float(put_oi / call_oi)
            
    return strike_pcr

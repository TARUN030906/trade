from typing import List
import logging
from core.services.derivatives.models import OptionChainItem

logger = logging.getLogger(__name__)

def calculate_max_pain(option_chain: List[OptionChainItem], spot_price: float) -> float:
    """
    Calculates the Max Pain strike level where options writers/sellers stand to lose the minimum capital.
    Formula:
      For each strike K (candidate expiration price):
        Loss(K) = sum_{item} (
            max(item.strike - K, 0) * item.call.OI +
            max(K - item.strike, 0) * item.put.OI
        )
      Select K where Loss(K) is minimized.
    """
    if not option_chain:
        return spot_price
        
    candidate_strikes = [item.strike for item in option_chain]
    if not candidate_strikes:
        return spot_price
        
    min_loss = float("inf")
    best_strike = spot_price
    
    for K in candidate_strikes:
        total_loss = 0.0
        for item in option_chain:
            # Call option loss to writers if spot expires at K
            # Call writer loses if spot > strike (K > item.strike)
            if item.call and item.call.open_interest > 0 and K < item.strike:
                loss = (item.strike - K) * item.call.open_interest
                total_loss += loss
            # Put option loss to writers if spot expires at K
            # Put writer loses if spot < strike (K < item.strike)
            if item.put and item.put.open_interest > 0 and K > item.strike:
                loss = (K - item.strike) * item.put.open_interest
                total_loss += loss
                
        if total_loss < min_loss:
            min_loss = total_loss
            best_strike = K
            
    return float(best_strike)

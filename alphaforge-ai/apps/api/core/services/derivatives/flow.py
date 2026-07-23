import logging
from typing import List, Dict, Any
from core.services.derivatives.models import OptionChainItem, FlowSummary

logger = logging.getLogger(__name__)

def evaluate_option_flow(option_chain: List[OptionChainItem]) -> FlowSummary:
    """
    Analyzes trading flow metrics: volume/OI concentrations, unusual volume alerts, large block trades.
    """
    total_volume = 0
    large_trade_volume = 0
    unusual_activity_count = 0
    
    volumes = []
    
    for item in option_chain:
        for opt in [item.call, item.put]:
            if not opt:
                continue
                
            vol = opt.volume
            oi = opt.open_interest
            
            total_volume += vol
            if vol > 0:
                volumes.append((item.strike, opt.option_type.value, vol))
                
            # Block trade heuristics (e.g. trading volume > 10,000 contracts in single strike)
            if vol >= 10000:
                large_trade_volume += vol
                
            # Unusual volume activity check (Volume / OI ratio greater than 2.0 with significant volume)
            if oi > 0 and vol > 1000 and (vol / oi) > 2.0:
                unusual_activity_count += 1
                
    # Sort volumes to calculate top concentration ratios
    sorted_vols = sorted(volumes, key=lambda x: x[2], reverse=True)
    top_3_volume = sum(x[2] for x in sorted_vols[:3])
    
    vol_concentration = 0.0
    if total_volume > 0:
        vol_concentration = float(top_3_volume / total_volume)
        
    strike_representation = 0.0
    if sorted_vols:
        strike_representation = float(sorted_vols[0][2] / total_volume) if total_volume > 0 else 0.0
        
    return FlowSummary(
        large_trade_volume=large_trade_volume,
        volume_concentration=vol_concentration,
        strike_concentration=strike_representation,
        expiry_concentration=0.0, # Filled in multi-expiry coordination level
        unusual_activity_count=unusual_activity_count
    )

from typing import Dict
from core.services.derivatives.models import OIBuildUpType

def classify_oi_buildup(price_change: float, oi_change: int) -> OIBuildUpType:
    """
    Classifies the Open Interest build-up dynamic for an option or future.
    Rules:
      - Long Buildup: Price increases, Open Interest increases (bullish positions added).
      - Short Buildup: Price decreases, Open Interest increases (bearish positions added).
      - Long Unwinding: Price decreases, Open Interest decreases (bulls exiting).
      - Short Covering: Price increases, Open Interest decreases (shorts covering / short squeeze).
    """
    if oi_change > 0:
        if price_change > 0:
            return OIBuildUpType.LONG_BUILDUP
        elif price_change < 0:
            return OIBuildUpType.SHORT_BUILDUP
    elif oi_change < 0:
        if price_change < 0:
            return OIBuildUpType.LONG_UNWINDING
        elif price_change > 0:
            return OIBuildUpType.SHORT_COVERING
            
    return OIBuildUpType.NEUTRAL

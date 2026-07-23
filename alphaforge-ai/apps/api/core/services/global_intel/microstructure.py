import numpy as np
from typing import Dict, Any, List

class MarketMicrostructureEngine:
    """
    Analyzes high-frequency order flows, bid-ask spreads, depth levels, and market volatility regimes.
    """
    @staticmethod
    def calculate_spread_metrics(ask_price: float, bid_price: float) -> Dict[str, float]:
        """
        Computes absolute bid-ask spread and standard percentage spread in basis points (bps).
        """
        if ask_price <= 0 or bid_price <= 0:
            return {"spread_absolute": 0.0, "spread_bps": 0.0}
            
        spread = ask_price - bid_price
        mid_price = (ask_price + bid_price) / 2.0
        
        spread_bps = (spread / mid_price) * 10000 if mid_price > 0 else 0.0
        return {
            "spread_absolute": float(spread),
            "spread_bps": float(spread_bps)
        }

    @staticmethod
    def evaluate_order_book_depth(
        asks: List[tuple[float, float]], # List of (price, size)
        bids: List[tuple[float, float]]
    ) -> Dict[str, float]:
        """
        Estimates total volume available within close distance (e.g. 1%) from the mid price.
        """
        if not asks or not bids:
            return {"total_ask_depth": 0.0, "total_bid_depth": 0.0, "imbalance_ratio": 0.0}
            
        best_ask = asks[0][0]
        best_bid = bids[0][0]
        mid = (best_ask + best_bid) / 2.0
        
        # Calculate within 1% threshold
        upper_limit = mid * 1.01
        lower_limit = mid * 0.99
        
        ask_qty = sum(qty for price, qty in asks if price <= upper_limit)
        bid_qty = sum(qty for price, qty in bids if price >= lower_limit)
        
        total = ask_qty + bid_qty
        imbalance = (bid_qty - ask_qty) / total if total > 0 else 0.0
        
        return {
            "total_ask_depth": float(ask_qty),
            "total_bid_depth": float(bid_qty),
            "imbalance_ratio": float(imbalance)
        }

    @staticmethod
    def classify_volatility_regime(historical_vols: List[float]) -> str:
        """
        Classifies volatility regime based on current volatility percentiles.
        """
        if len(historical_vols) < 10:
            return "NORMAL"
            
        current = historical_vols[-1]
        p75 = np.percentile(historical_vols, 75)
        p25 = np.percentile(historical_vols, 25)
        
        if current > p75:
            return "HIGH_VOLATILITY"
        elif current < p25:
            return "LOW_VOLATILITY"
        return "NORMAL"

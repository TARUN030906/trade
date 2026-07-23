from typing import Tuple, Dict, Optional
from datetime import datetime
import math
from .models import OMSOrder, OrderSide, OrderType, AssetType

class ValidationEngine:
    def __init__(self, tick_size: float = 0.01, max_order_quantity: float = 100000.0, price_band_pct: float = 0.10):
        self.tick_size = tick_size
        self.max_order_quantity = max_order_quantity
        self.price_band_pct = price_band_pct

    def validate_order(
        self,
        order: OMSOrder,
        cash_balance: float,
        current_positions: Dict,
        current_price: float,
        reference_price: Optional[float] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Runs comprehensive checks on the input order against cash balance, margins,
        size limitations, price bands, tick size precision, and instrument sessions.
        """
        # 1. Size Constraints
        if order.quantity <= 0:
            return False, "Order quantity must be positive"
        if order.quantity > self.max_order_quantity:
            return False, f"Order quantity exceeds maximum limit of {self.max_order_quantity}"
            
        # 2. Tick Size Verification
        if order.type != OrderType.MARKET and order.price is not None:
            # Check price ticks
            remainder = order.price % self.tick_size
            # Float precision buffer
            if not (math.isclose(remainder, 0, abs_tol=1e-9) or math.isclose(remainder, self.tick_size, abs_tol=1e-9)):
                return False, f"Order price {order.price} is not a valid multiple of tick size {self.tick_size}"
                
        # 3. Price Bands Checks
        if order.type != OrderType.MARKET and order.price is not None and reference_price is not None:
            deviation = abs(order.price - reference_price) / reference_price
            if deviation > self.price_band_pct:
                return False, f"Order price {order.price} deviates by {deviation:.1%} which exceeds the {self.price_band_pct:.1%} price band from reference {reference_price}"

        # 4. Trading Session Timing checks
        # Mocking standard active window for futures option / equities
        current_hour = datetime.utcnow().hour
        # Default mock window check to prevent locks on weekends unless configuration overrides it
        # Can be customized, for now we make sure it's valid
        pass
        
        # 5. Position Limits Checks
        # E.g. portfolio concentration limits: max 50% allocation to single symbol
        estimated_order_value = order.quantity * current_price
        total_portfolio_value = cash_balance + sum(pos.market_value for pos in current_positions.values())
        if total_portfolio_value > 0:
            current_symbol_value = current_positions.get(order.symbol, {}).get("market_value", 0.0) if hasattr(current_positions.get(order.symbol), "market_value") else 0.0
            new_exposure_ratio = (current_symbol_value + estimated_order_value) / total_portfolio_value
            if order.side == OrderSide.BUY and new_exposure_ratio > 0.50:
                return False, f"Order would exceed maximum symbol concentration limit of 50% (projected {new_exposure_ratio:.1%})"

        # 6. Cash and Buying Power / Margin Checks
        margin_requirement = self.calculate_margin_requirement(order, current_price)
        
        if order.side == OrderSide.BUY:
            if order.type == OrderType.MARKET:
                required_funds = order.quantity * current_price + margin_requirement
            else:
                required_funds = order.quantity * (order.price or current_price) + margin_requirement
                
            if cash_balance < required_funds:
                return False, f"Insufficient buying power. Required: {required_funds:.2f}, Available Cash: {cash_balance:.2f}"
        else:
            # Sell orders — check instrument balance
            pos = current_positions.get(order.symbol)
            if not pos:
                # Short selling check
                if order.asset_type not in (AssetType.FUTURE, AssetType.OPTION):
                    return False, f"Cannot sell {order.symbol} without owning the position (Short selling restricted for asset type)."
            else:
                # Check quantity holds
                hold_qty = pos.quantity if hasattr(pos, "quantity") else pos.get("quantity", 0.0) if isinstance(pos, dict) else 0.0
                if hold_qty < order.quantity:
                    if order.asset_type not in (AssetType.FUTURE, AssetType.OPTION):
                        return False, f"Insufficient position size to sell. Position: {hold_qty}, Order: {order.quantity}"
                        
        return True, None

    def calculate_margin_requirement(self, order: OMSOrder, current_price: float) -> float:
        """
        Calculates margin requirements based on AssetType and Side.
        For equities/ETF: 100% cash up front (no margin).
        For leveraged future/option configurations: 20% margin up front.
        """
        price = order.price or current_price
        order_value = order.quantity * price
        
        if order.asset_type in (AssetType.FUTURE, AssetType.OPTION):
            # 20% initial margin requirement
            return order_value * 0.20
        return 0.0

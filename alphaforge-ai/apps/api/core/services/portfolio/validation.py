from typing import Dict, Tuple, Optional
from .models import PaperOrder, OrderSide, PositionState, OrderType

def validate_order(
    order: PaperOrder,
    cash_balance: float,
    open_positions: Dict[str, PositionState],
    current_asset_price: float
) -> Tuple[bool, Optional[str]]:
    """
    Validates a paper order against current cash and position holdings.
    Returns (is_valid, error_reason).
    """
    if order.quantity <= 0:
        return False, "Order quantity must be greater than zero"
        
    estimated_price = order.price if order.price else current_asset_price
    if estimated_price <= 0:
        return False, "Invalid asset price representation for validation"
        
    order_value = order.quantity * estimated_price
    
    if order.side == OrderSide.BUY:
        # Check standard buying power
        if order_value > cash_balance:
            return False, f"Insufficient buying power. Requires ${order_value:,.2f}, current cash is ${cash_balance:,.2f}"
    else:  # OrderSide.SELL
        # Check if exiting a long position or opening a short position
        position = open_positions.get(order.symbol)
        
        # If no position, selling opens a short position, which acts like short-selling.
        # Short selling requires margin (or cash margin validation). Let's simulate a 50% margin requirement.
        if not position or position.quantity <= 0:
            required_margin = order_value * 0.50
            if required_margin > cash_balance:
                return False, f"Insufficient initial margin to open Short. Requires ${required_margin:,.2f}"
        else:
            # Closing long position. Make sure we don't oversell more than we hold.
            held_quantity = position.quantity
            if order.quantity > held_quantity:
                return False, f"Cannot sell {order.quantity} of {order.symbol}. Current position holding is {held_quantity}"
                
    return True, None

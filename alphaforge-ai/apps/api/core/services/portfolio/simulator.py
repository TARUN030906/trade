import random
from typing import Tuple
from .models import PaperOrder, OrderType, OrderSide

class SlippageSimulator:
    """Simulates market order execution slippage."""
    def __init__(self, base_rate: float = 0.0005):  # 5 bps
        self.base_rate = base_rate
        
    def calculate_price(self, side: OrderSide, current_price: float) -> float:
        # Add random walk variance to slippage rate (e.g. ±2 bps)
        variance = random.uniform(-0.0002, 0.0002)
        rate = max(0.0001, self.base_rate + variance)
        
        if side == OrderSide.BUY:
            return current_price * (1.0 + rate)
        else:
            return current_price * (1.0 - rate)

class CommissionModel:
    """Calculates trade commission transaction charges."""
    def __init__(self, flat_fee: float = 1.0, rate: float = 0.0002):  # $1 flat + 2 bps
        self.flat_fee = flat_fee
        self.rate = rate
        
    def calculate_commission(self, quantity: float, price: float) -> float:
        value = quantity * price
        return self.flat_fee + (value * self.rate)

class FillSimulator:
    """Orchestrates order fills and pricing matching logic."""
    def __init__(self, slippage_rate: float = 0.0005, flat_commission: float = 1.0):
        self.slippage = SlippageSimulator(slippage_rate)
        self.commission = CommissionModel(flat_commission)
        
    def simulate_fill(self, order: PaperOrder, current_price: float) -> Tuple[float, float, float]:
        """
        Attempts to fill the order at current_price.
        Returns: (filled_quantity, execution_price, commission).
        Returns (0.0, 0.0, 0.0) if conditions for order types are not met.
        """
        qty = order.quantity - order.filled_quantity
        if qty <= 0:
            return 0.0, 0.0, 0.0
            
        exec_price = 0.0
        fill_qty = 0.0
        
        if order.type == OrderType.MARKET:
            fill_qty = qty
            exec_price = self.slippage.calculate_price(order.side, current_price)
            
        elif order.type == OrderType.LIMIT:
            # BUY limit fills if market price is below limit price
            # SELL limit fills if market price is above limit price
            if order.side == OrderSide.BUY and current_price <= order.price:
                # Simulate partial fills randomly in low volumes (e.g. 90-100%)
                fill_qty = qty * random.uniform(0.9, 1.0)
                exec_price = order.price
            elif order.side == OrderSide.SELL and current_price >= order.price:
                fill_qty = qty * random.uniform(0.9, 1.0)
                exec_price = order.price
                
        elif order.type == OrderType.STOP:
            # STOP order triggers once price crosses stop threshold, turning into a MARKET order
            if order.side == OrderSide.BUY and current_price >= order.stop_price:
                fill_qty = qty
                exec_price = self.slippage.calculate_price(order.side, current_price)
            elif order.side == OrderSide.SELL and current_price <= order.stop_price:
                fill_qty = qty
                exec_price = self.slippage.calculate_price(order.side, current_price)
                
        elif order.type == OrderType.STOP_LIMIT:
            # STOP_LIMIT order triggers on stop price, then matches limit price
            if order.side == OrderSide.BUY and current_price >= order.stop_price:
                if current_price <= order.price:
                    fill_qty = qty
                    exec_price = order.price
            elif order.side == OrderSide.SELL and current_price <= order.stop_price:
                if current_price >= order.price:
                    fill_qty = qty
                    exec_price = order.price
                    
        if fill_qty > 0.0:
            comm = self.commission.calculate_commission(fill_qty, exec_price)
            return fill_qty, exec_price, comm
            
        return 0.0, 0.0, 0.0

import uuid
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from .models import PaperOrder, TradeRecord, OrderStatus, OrderType, OrderSide, PositionState
from .validation import validate_order
from .simulator import FillSimulator

class PaperOrderService:
    """Manages order submission, validation, matching ticks, and lifecycles."""
    
    def __init__(self, slippage_rate: float = 0.0005, flat_commission: float = 1.0):
        self.active_orders: Dict[str, PaperOrder] = {}
        self.simulator = FillSimulator(slippage_rate, flat_commission)
        
    def submit_order(
        self,
        order: PaperOrder,
        cash_balance: float,
        open_positions: Dict[str, PositionState],
        current_price: float
    ) -> Tuple[bool, Optional[str]]:
        """
        Validates and registers an order in the active queue.
        Fills immediately if it's a MARKET order.
        """
        is_valid, error = validate_order(order, cash_balance, open_positions, current_price)
        if not is_valid:
            order.status = OrderStatus.REJECTED
            order.updated_at = datetime.utcnow()
            return False, error
            
        order.status = OrderStatus.PENDING
        order.updated_at = datetime.utcnow()
        self.active_orders[order.id] = order
        
        # If MARKET, attempt immediate fill simulation
        if order.type == OrderType.MARKET:
            fill_qty, exec_price, comm = self.simulator.simulate_fill(order, current_price)
            if fill_qty > 0.0:
                order.filled_quantity += fill_qty
                order.status = OrderStatus.FILLED
                order.updated_at = datetime.utcnow()
                
        return True, None
        
    def cancel_order(self, order_id: str) -> Tuple[bool, Optional[str]]:
        """Cancels a pending or partially filled order."""
        if order_id not in self.active_orders:
            return False, "Order ID not found"
            
        order = self.active_orders[order_id]
        if order.status in [OrderStatus.FILLED, OrderStatus.CANCELLED, OrderStatus.REJECTED]:
            return False, f"Cannot cancel order in status: {order.status.value}"
            
        order.status = OrderStatus.CANCELLED
        order.updated_at = datetime.utcnow()
        # Remove from active map once terminated
        del self.active_orders[order_id]
        return True, None
        
    def match_market_tick(self, symbol: str, current_price: float) -> List[TradeRecord]:
        """
        Matches incoming price tick updates against pending limit/stop orders.
        Returns a list of TradeRecords representing execution fills.
        """
        fills: List[TradeRecord] = []
        finished_order_ids: List[str] = []
        
        for order_id, order in self.active_orders.items():
            if order.symbol != symbol:
                continue
                
            if order.status not in [OrderStatus.PENDING, OrderStatus.PARTIALLY_FILLED]:
                continue
                
            fill_qty, exec_price, comm = self.simulator.simulate_fill(order, current_price)
            if fill_qty > 0.0:
                order.filled_quantity += fill_qty
                order.updated_at = datetime.utcnow()
                
                # Check status
                if order.filled_quantity >= order.quantity:
                    order.status = OrderStatus.FILLED
                    finished_order_ids.append(order_id)
                else:
                    order.status = OrderStatus.PARTIALLY_FILLED
                    
                # Create TradeRecord trade execution trace
                trade = TradeRecord(
                    id=str(uuid.uuid4()),
                    order_id=order.id,
                    portfolio_id=order.portfolio_id,
                    symbol=order.symbol,
                    asset_type=order.asset_type,
                    side=order.side,
                    quantity=fill_qty,
                    price=exec_price,
                    execution_time=datetime.utcnow(),
                    commission=comm,
                    slippage=abs(exec_price - current_price)
                )
                fills.append(trade)
                
        # Clean up filled orders from active matching dictionary
        for oid in finished_order_ids:
            if oid in self.active_orders:
                del self.active_orders[oid]
                
        return fills

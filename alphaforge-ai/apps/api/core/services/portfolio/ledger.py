from typing import Dict, List, Tuple
from collections import deque
from .models import TradeRecord, OrderSide, PositionSide

class CostBasisCalculator:
    """Computes cost basis and realized PnL using FIFO or Average Cost methods."""
    
    def __init__(self, method: str = "AVERAGE_COST"):
        self.method = method  # "FIFO" or "AVERAGE_COST"
        # Stores active holdings as: {symbol: {"quantity": float, "average_price": float, "fifo_queue": deque}}
        # The fifo_queue holds tuples: (quantity, price)
        self.holdings: Dict[str, Dict] = {}
        
    def process_trade(self, trade: TradeRecord) -> Tuple[float, float, float]:
        """
        Processes a trade and returns: (new_quantity, new_avg_price, realized_pnl).
        Can handle transition of positions across long/short sides.
        """
        symbol = trade.symbol
        side = trade.side
        qty = trade.quantity
        price = trade.price
        
        if symbol not in self.holdings:
            self.holdings[symbol] = {
                "quantity": 0.0,
                "average_price": 0.0,
                "fifo_queue": deque()
            }
            
        holding = self.holdings[symbol]
        current_qty = holding["quantity"]
        current_avg = holding["average_price"]
        fifo_q = holding["fifo_queue"]
        
        realized_pnl = 0.0
        
        # Determine if this trade increases or reduces the current position side.
        # Position is LONG if quantity > 0, SHORT if quantity < 0, Flat if quantity == 0.
        
        if current_qty == 0.0:
            # Open new position
            holding["quantity"] = qty if side == OrderSide.BUY else -qty
            holding["average_price"] = price
            fifo_q.append((qty, price))
            return holding["quantity"], price, 0.0
            
        current_side = PositionSide.LONG if current_qty > 0 else PositionSide.SHORT
        trade_side = PositionSide.LONG if side == OrderSide.BUY else PositionSide.SHORT
        
        if current_side == trade_side:
            # Increasing the position
            new_qty = current_qty + (qty if side == OrderSide.BUY else -qty)
            
            if self.method == "AVERAGE_COST":
                new_avg = ((abs(current_qty) * current_avg) + (qty * price)) / abs(new_qty)
            else:  # FIFO
                new_avg = ((abs(current_qty) * current_avg) + (qty * price)) / abs(new_qty)
                
            holding["quantity"] = new_qty
            holding["average_price"] = new_avg
            fifo_q.append((qty, price))
            
        else:
            # Reducing position or reversing direction
            reduce_qty = min(abs(current_qty), qty)
            remaining_trade_qty = qty - reduce_qty
            
            # Pnl calculation for the reduced part
            if self.method == "AVERAGE_COST":
                # realized PnL = (sell_price - buy_price) * side * qty
                multiplier = 1.0 if current_side == PositionSide.LONG else -1.0
                realized_pnl += (price - current_avg) * multiplier * reduce_qty
                
                # Deduct fees and update quantity
                new_qty = current_qty - (reduce_qty if side == OrderSide.SELL else -reduce_qty)
                holding["quantity"] = new_qty
                # average price remains unchanged when reducing average cost basis
                if new_qty == 0.0:
                    holding["average_price"] = 0.0
            else:  # FIFO
                multiplier = 1.0 if current_side == PositionSide.LONG else -1.0
                qty_to_reduce = reduce_qty
                while qty_to_reduce > 0 and fifo_q:
                    fifo_qty, fifo_price = fifo_q[0]
                    if fifo_qty <= qty_to_reduce:
                        realized_pnl += (price - fifo_price) * multiplier * fifo_qty
                        qty_to_reduce -= fifo_qty
                        fifo_q.popleft()
                    else:
                        realized_pnl += (price - fifo_price) * multiplier * qty_to_reduce
                        fifo_q[0] = (fifo_qty - qty_to_reduce, fifo_price)
                        qty_to_reduce = 0
                
                new_qty = current_qty - (reduce_qty if side == OrderSide.SELL else -reduce_qty)
                holding["quantity"] = new_qty
                
                if new_qty == 0.0:
                    holding["average_price"] = 0.0
                else:
                    # Recompute average price of FIFO leftovers
                    total_fifo_val = sum(q * p for q, p in fifo_q)
                    total_fifo_qty = sum(q for q, p in fifo_q)
                    holding["average_price"] = total_fifo_val / total_fifo_qty if total_fifo_qty > 0 else 0.0
                    
            # Handle reverse direction/flip
            if remaining_trade_qty > 0.0:
                holding["quantity"] = remaining_trade_qty if side == OrderSide.BUY else -remaining_trade_qty
                holding["average_price"] = price
                fifo_q.clear()
                fifo_q.append((remaining_trade_qty, price))
                
        return holding["quantity"], holding["average_price"], realized_pnl

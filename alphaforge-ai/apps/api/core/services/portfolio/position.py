from typing import Dict, Optional, Tuple
from .models import PositionState, ClosedHolding, TradeRecord, PositionSide, AssetType

class PositionManager:
    """Manages tracking, valuation, and life-cycle of open and closed positions."""
    
    def __init__(self):
        self.positions: Dict[str, PositionState] = {}
        self.closed_holdings: Dict[str, ClosedHolding] = {}
        
    def get_position(self, symbol: str) -> Optional[PositionState]:
        return self.positions.get(symbol)
        
    def apply_trade_to_position(
        self,
        trade: TradeRecord,
        new_qty: float,
        new_avg_price: float,
        realized_pnl: float
    ) -> Tuple[Optional[PositionState], Optional[ClosedHolding]]:
        """
        Updates active positions or logs closed holdings based on cost basis updates.
        Returns: (updated_position, logged_closed_holding).
        """
        symbol = trade.symbol
        abs_qty = abs(new_qty)
        
        if abs_qty == 0.0:
            # Position was completely closed out
            if symbol in self.positions:
                del self.positions[symbol]
                
            # Log to closed holdings
            if symbol not in self.closed_holdings:
                self.closed_holdings[symbol] = ClosedHolding(
                    symbol=symbol,
                    asset_type=trade.asset_type,
                    realized_pnl=0.0,
                    total_trades=0
                )
                
            ch = self.closed_holdings[symbol]
            ch.realized_pnl += realized_pnl
            ch.total_trades += 1
            return None, ch
            
        else:
            # Position remains open or has reversed direction
            side = PositionSide.LONG if new_qty > 0.0 else PositionSide.SHORT
            
            if symbol not in self.positions:
                self.positions[symbol] = PositionState(
                    symbol=symbol,
                    asset_type=trade.asset_type,
                    side=side,
                    quantity=abs_qty,
                    average_price=new_avg_price,
                    market_price=trade.price,
                    market_value=abs_qty * trade.price,
                    unrealized_pnl=0.0,
                    realized_pnl=0.0,
                    daily_pnl=0.0,
                    exposure=abs_qty * trade.price
                )
            else:
                pos = self.positions[symbol]
                pos.side = side
                pos.quantity = abs_qty
                pos.average_price = new_avg_price
                
            pos = self.positions[symbol]
            pos.realized_pnl += realized_pnl
            self.update_valuation(symbol, trade.price)
            return pos, None
            
    def update_valuation(self, symbol: str, current_price: float, prev_close_price: Optional[float] = None) -> Optional[PositionState]:
        """Recalculates position PnL, market values, and exposure based on a price tick."""
        if symbol not in self.positions:
            return None
            
        pos = self.positions[symbol]
        pos.market_price = current_price
        
        # Exposure is absolute market value of the position
        pos.exposure = pos.quantity * current_price
        
        if pos.side == PositionSide.LONG:
            pos.market_value = pos.quantity * current_price
            pos.unrealized_pnl = (current_price - pos.average_price) * pos.quantity
            
            # Daily P&L calculations
            if prev_close_price is not None and prev_close_price > 0.0:
                pos.daily_pnl = (current_price - prev_close_price) * pos.quantity
            else:
                pos.daily_pnl = pos.unrealized_pnl
        else:  # PositionSide.SHORT
            # Short position market value = (2 * avg - current) * qty
            pos.market_value = (2.0 * pos.average_price - current_price) * pos.quantity
            pos.unrealized_pnl = (pos.average_price - current_price) * pos.quantity
            
            # Daily P&L calculations
            if prev_close_price is not None and prev_close_price > 0.0:
                pos.daily_pnl = (prev_close_price - current_price) * pos.quantity
            else:
                pos.daily_pnl = pos.unrealized_pnl
                
        return pos

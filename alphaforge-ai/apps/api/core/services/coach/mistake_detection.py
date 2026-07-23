import logging
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from core.models.trading import Trade

logger = logging.getLogger(__name__)

class MistakeDetectionEngine:
    @staticmethod
    async def detect_mistakes(db: AsyncSession, user_id: Any, trades: List[Trade]) -> List[Dict[str, Any]]:
        """
        Identify trading execution errors from trade metrics.
        """
        mistakes = []
        if not trades:
            return mistakes
            
        logger.info(f"Running mistake detection on {len(trades)} trades for user {user_id}")
        
        # 1. Early Profit Booking
        # Check if win trades have short holding time compared to loss trades
        win_holds = []
        loss_holds = []
        
        # Simple analysis of order records
        # If we have trades, we can pair buy/sells
        for i in range(len(trades) - 1):
            t1 = trades[i]
            t2 = trades[i+1]
            if t1.symbol == t2.symbol and t1.order.side != t2.order.side:
                hold = abs((t2.executed_at - t1.executed_at).total_seconds()) / 60.0 # minutes
                pnl = (float(t2.price) - float(t1.price)) * float(t1.quantity)
                if t1.order.side.upper() == "SELL":
                    pnl = -pnl # invert for shorts
                    
                if pnl > 0:
                    win_holds.append(hold)
                else:
                    loss_holds.append(hold)
                    
        avg_win_hold = sum(win_holds) / len(win_holds) if win_holds else 0.0
        avg_loss_hold = sum(loss_holds) / len(loss_holds) if loss_holds else 0.0
        
        if avg_win_hold > 0 and avg_loss_hold > 2.0 * avg_win_hold:
            mistakes.append({
                "type": "Early Profit Booking",
                "severity": "MEDIUM",
                "description": f"Losing positions are held on average {round(avg_loss_hold, 1)}m, which is more than double your win hold time of {round(avg_win_hold, 1)}m.",
                "remedy": "Set clear targets and let winners run using trailing stop losses."
            })
            
        # 2. Risk rules - Stop Loss Widening
        # Look at orders list to see if modified.
        # We can also search if they had stop losses.
        no_stop_loss_count = 0
        for trade in trades:
            # Check orders for stop losses. If price is 0 or no stop loss set
            if hasattr(trade.order, "price") and float(trade.order.price) <= 0:
                no_stop_loss_count += 1
                
        if no_stop_loss_count / len(trades) > 0.5:
            mistakes.append({
                "type": "Trading Without Stop Loss",
                "severity": "HIGH",
                "description": f"{round((no_stop_loss_count / len(trades)) * 100, 1)}% of your trades were executed without predefined stop orders.",
                "remedy": "Always enter a stop loss order concurrently with every position entry."
            })
            
        # 3. Revenge/Chasing behavior: trades executed in very rapid successions
        rapid_trades_count = 0
        for j in range(1, len(trades)):
            interval = (trades[j].executed_at - trades[j-1].executed_at).total_seconds() / 60.0
            if interval < 5.0: # under 5 minutes
                rapid_trades_count += 1
                
        if rapid_trades_count >= 3:
            mistakes.append({
                "type": "Chasing/Revenge Trading",
                "severity": "HIGH",
                "description": f"Spike detected: {rapid_trades_count} trades were executed within 5-minute intervals of each other.",
                "remedy": "Step away from the screen for at least 15 minutes after key executions."
            })
            
        return mistakes

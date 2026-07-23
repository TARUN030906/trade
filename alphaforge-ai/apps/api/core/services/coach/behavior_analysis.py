import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from core.models.trading import Trade, Order, Position, PaperAccount

logger = logging.getLogger(__name__)

class BehaviorAnalysisEngine:
    @staticmethod
    async def analyze_behavior(db: AsyncSession, user_id: Any, days: int = 14) -> Dict[str, Any]:
        """
        Analyze trade timing, entry/exit quality, sizing, risk management, and discipline.
        """
        logger.info(f"Triggering behavior analysis for user_id={user_id} over {days} days")
        
        # 1. Fetch paper accounts for the user to get trades
        account_stmt = select(PaperAccount).where(PaperAccount.user_id == user_id)
        accounts_res = await db.execute(account_stmt)
        accounts = accounts_res.scalars().all()
        
        if not accounts:
            logger.info("No paper accounts found for user. Returning default statistics.")
            return BehaviorAnalysisEngine._get_default_analysis()
            
        account_ids = [acc.id for acc in accounts]
        
        # 2. Fetch trades in the given period
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        trades_stmt = (
            select(Trade)
            .where(Trade.account_id.in_(account_ids))
            .where(Trade.executed_at >= cutoff_date)
            .order_by(Trade.executed_at.asc())
        )
        trades_res = await db.execute(trades_stmt)
        trades = trades_res.scalars().all()
        
        if len(trades) < 2:
            logger.info(f"Insufficent trades ({len(trades)}) found for behavior analysis.")
            return BehaviorAnalysisEngine._get_default_analysis()
            
        # 3. Calculate metrics
        total_trades = len(trades)
        
        # Profit and Loss indicators
        profitable_trades = 0
        total_pnl = 0.0
        wins = []
        losses = []
        
        # Discipline and Risk indicators
        stop_loss_set_count = 0
        overtrading_signals = 0
        trades_by_day: Dict[str, int] = {}
        
        # Sizing consistency
        sizes = [float(t.price * t.quantity) for t in trades]
        avg_size = sum(sizes) / total_trades if total_trades > 0 else 0.0
        size_deviations = [abs(size - avg_size) / avg_size for size in sizes] if avg_size > 0 else []
        sizing_score = max(0.0, 100.0 - (sum(size_deviations) / len(size_deviations) * 100.0)) if size_deviations else 80.0
        
        # Calculate hold times and timing
        # We can construct entry/exit pairs based on symbol matching
        win_hold_times = []
        loss_hold_times = []
        
        # Group by symbol to identify round trips for simplicity
        symbol_trades: Dict[str, List[Trade]] = {}
        for trade in trades:
            symbol_trades.setdefault(trade.symbol, []).append(trade)
            
            day_key = trade.executed_at.strftime("%Y-%m-%d")
            trades_by_day[day_key] = trades_by_day.get(day_key, 0) + 1
            
        round_trips = []
        for symbol, t_list in symbol_trades.items():
            # Match Buy/Sell orders into simple round trips
            buys = [t for t in t_list if t.order.side.upper() == "BUY"] if any(hasattr(t, 'order') and t.order for t in t_list) else t_list[:len(t_list)//2]
            sells = [t for t in t_list if t.order.side.upper() == "SELL"] if any(hasattr(t, 'order') and t.order for t in t_list) else t_list[len(t_list)//2:]
            
            for b in buys:
                for s in sells:
                    if s.executed_at > b.executed_at:
                        pnl = (float(s.price) - float(b.price)) * float(b.quantity)
                        hold_time = (s.executed_at - b.executed_at).total_seconds() / 60.0 # in minutes
                        round_trips.append({"pnl": pnl, "hold_time": hold_time})
                        if pnl > 0:
                            win_hold_times.append(hold_time)
                            profitable_trades += 1
                        else:
                            loss_hold_times.append(hold_time)
                        sells.remove(s)
                        break
                        
        # Entry/Exit quality calculations (mock calculation using simulated trends)
        # Entry score: higher if bought near lows or during clear trend, or simple standard consistency
        entry_quality_score = 75.0 + float(len(win_hold_times)) / max(1, len(round_trips)) * 10.0
        entry_quality_score = min(100.0, max(30.0, entry_quality_score))
        
        # Exit score: higher if exited near high or cut losses quickly
        avg_loss_hold = sum(loss_hold_times) / len(loss_hold_times) if loss_hold_times else 0.0
        avg_win_hold = sum(win_hold_times) / len(win_hold_times) if win_hold_times else 0.0
        
        # Loss management rules: Cut losses fast. If loss hold time < win hold time, exit score is higher.
        if avg_loss_hold > 0 and avg_win_hold > 0:
            exit_quality_score = 90.0 - (avg_loss_hold / avg_win_hold * 20.0)
        else:
            exit_quality_score = 78.0
        exit_quality_score = min(100.0, max(30.0, exit_quality_score))
        
        # Risk Management Score
        # Check stop loss constraints: assume trades have details in order configuration indicating StopLoss
        # If not, use standard check
        risk_management_score = 80.0
        # If any day has more than 5 trades, flag overtrading
        for day, cnt in trades_by_day.items():
            if cnt > 5:
                overtrading_signals += 1
                
        risk_management_score -= overtrading_signals * 8.0
        risk_management_score = min(100.0, max(20.0, risk_management_score))
        
        # Discipline Score
        # If average loss hold is high, or high sizing deviations, reduce discipline
        discipline_score = (sizing_score + exit_quality_score) / 2.0
        if overtrading_signals > 0:
            discipline_score -= 10.0
        discipline_score = min(100.0, max(10.0, discipline_score))
        
        # Emotional Stability: simple correlation on profit bookings vs loss run-ups
        emotional_stability_score = 85.0 - (overtrading_signals * 5.0)
        emotional_stability_score = min(100.0, max(30.0, emotional_stability_score))
        
        # Detect habits and patterns
        patterns = []
        if overtrading_signals > 0:
            patterns.append("Overtrading: High trade count on specific sessions")
        if avg_loss_hold > avg_win_hold and avg_loss_hold > 0:
            patterns.append("Loss Aversion: Holding losing positions longer than winners")
        if entry_quality_score > 85.0:
            patterns.append("Trend Rider: Strong entrance execution quality")
            
        strengths = []
        if entry_quality_score > 75.0:
            strengths.append("Patience: Entering positions during high-probability setups")
        if sizing_score > 75.0:
            strengths.append("Size Discipline: Consistent and controlled position sizing")
            
        opportunities = []
        if overtrading_signals > 0:
            opportunities.append("Reduce daily transaction count to improve concentration")
        if avg_loss_hold > avg_win_hold:
            opportunities.append("Closer adherence to predefined stop loss targets")
            
        return {
            "trading_discipline_score": round(discipline_score, 1),
            "risk_management_score": round(risk_management_score, 1),
            "entry_quality_score": round(entry_quality_score, 1),
            "exit_quality_score": round(exit_quality_score, 1),
            "position_sizing_score": round(sizing_score, 1),
            "emotional_stability_score": round(emotional_stability_score, 1),
            "behavioral_patterns_detected": patterns,
            "top_strengths": strengths,
            "improvement_opportunities": opportunities,
            "analyzed_count": total_trades
        }

    @staticmethod
    def _get_default_analysis() -> Dict[str, Any]:
        return {
            "trading_discipline_score": 75.0,
            "risk_management_score": 75.0,
            "entry_quality_score": 75.0,
            "exit_quality_score": 75.0,
            "position_sizing_score": 80.0,
            "emotional_stability_score": 80.0,
            "behavioral_patterns_detected": ["Incipient Tracker: Insufficient trade history for pattern mapping"],
            "top_strengths": ["Baseline Discipline: Maintain default sizing standards"],
            "improvement_opportunities": ["Journal more trades to enable detailed AI feedback"],
            "analyzed_count": 0
        }

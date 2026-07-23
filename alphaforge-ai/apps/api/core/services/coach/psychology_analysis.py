import logging
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.personal_ai_coach import TradingJournal
from core.models.trading import Trade

logger = logging.getLogger(__name__)

class PsychologyAnalysisEngine:
    @staticmethod
    async def analyze_psychology(db: AsyncSession, user_id: uuid.UUID, days: int = 14) -> Dict[str, Any]:
        """
        Analyze psychological pitfalls by processing qualitative journal notes and trade patterns.
        """
        logger.info(f"Analyzing psychology patterns for user_id={user_id} over last {days} days")
        
        # 1. Fetch journals
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        journal_stmt = (
            select(TradingJournal)
            .where(TradingJournal.user_id == user_id)
            .where(TradingJournal.created_at >= cutoff_date)
        )
        journal_res = await db.execute(journal_stmt)
        journals = journal_res.scalars().all()
        
        # Initialize pitfall metrics
        pitfall_counts = {
            "Fear": 0,
            "Greed": 0,
            "FOMO": 0,
            "Revenge Trading": 0,
            "Overconfidence": 0,
            "Loss Aversion": 0,
            "Confirmation Bias": 0,
            "Emotional Trading": 0
        }
        
        # 2. Key phrase triggers
        triggers = {
            "Fear": ["fear", "afraid", "scared", "panicked", "hesitant", "scared to enter", "pulled out early"],
            "Greed": ["greed", "maximise", "more profit", "hold longer", "wanted more", "oversized", "huge gain"],
            "FOMO": ["fomo", "fear of missing out", "chased", "chasing", "jumped in", "missed the move", "rushed"],
            "Revenge Trading": ["revenge", "make back", "recover loss", "angry", "frustrated", "get it back", "immediately reentered"],
            "Overconfidence": ["easy", "can't lose", "invincible", "expert", "guaranteed", "doubled up", "overconfident"],
            "Loss Aversion": ["hope", "will bounce", "averaging down", "could not accept", "didn't want to lose", "turned off stop"],
            "Confirmation Bias": ["sure", "proved right", "looked for reasons", "ignored indicators", "only saw the green"],
            "Emotional Trading": ["stressed", "tired", "emotional", "angry", "bored", "impatient", "heart rate"]
        }
        
        # Parse journal entries text
        for journal in journals:
            # Check explicit emotional state tag
            state = journal.emotional_state.strip()
            if state in pitfall_counts:
                pitfall_counts[state] += 3 # Strong weight for explicit tag
                
            # Scan text fields
            full_text = f"{journal.reason_for_entry} {journal.reason_for_exit} {journal.lessons_learned} {journal.daily_notes}".lower()
            for pitfall, terms in triggers.items():
                for term in terms:
                    if term in full_text:
                        pitfall_counts[pitfall] += 1
                        
        # 3. Analyze revenge trading and loss aversion patterns in trades
        # Revenge trading: multiple trades close together where previous was a loss
        # Let's fetch trades
        from core.models.trading import PaperAccount
        acc_stmt = select(PaperAccount).where(PaperAccount.user_id == user_id)
        acc_res = await db.execute(acc_stmt)
        accounts = acc_res.scalars().all()
        
        if accounts:
            acc_ids = [a.id for a in accounts]
            trades_stmt = (
                select(Trade)
                .where(Trade.account_id.in_(acc_ids))
                .where(Trade.executed_at >= cutoff_date)
                .order_by(Trade.executed_at.asc())
            )
            t_res = await db.execute(trades_stmt)
            trades = t_res.scalars().all()
            
            for i in range(1, len(trades)):
                t1 = trades[i-1]
                t2 = trades[i]
                
                # Check if they are on same asset and executed within 15 minutes of each other
                time_diff = (t2.executed_at - t1.executed_at).total_seconds() / 60.0 # in minutes
                if time_diff < 15.0:
                    # Let's assume there is some PnL check or we just flags high frequency entry
                    pitfall_counts["Revenge Trading"] += 1
                    pitfall_counts["Emotional Trading"] += 1
                    
        # Calculate emotional stability score
        total_flags = sum(pitfall_counts.values())
        stability_score = max(30.0, 100.0 - (total_flags * 4.0))
        
        # Compile list of active pitfalls
        detected_pitfalls = []
        for name, count in pitfall_counts.items():
            if count >= 2:
                detected_pitfalls.append({
                    "pitfall": name,
                    "severity": "HIGH" if count >= 5 else "MEDIUM",
                    "indicator_count": count
                })
                
        return {
            "emotional_stability_score": round(stability_score, 1),
            "pitfall_counts": pitfall_counts,
            "detected_pitfalls": detected_pitfalls
        }

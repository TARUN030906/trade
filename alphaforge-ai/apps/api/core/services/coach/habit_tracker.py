import logging
import uuid
from datetime import datetime, tzinfo
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from core.models.personal_ai_coach import ActiveHabit

logger = logging.getLogger(__name__)

class HabitTrackerService:
    @staticmethod
    async def get_active_habits(db: AsyncSession, user_id: uuid.UUID) -> List[ActiveHabit]:
        """
        Fetch active tracked habits for a user.
        """
        stmt = select(ActiveHabit).where(ActiveHabit.user_id == user_id).where(ActiveHabit.status == "ACTIVE")
        res = await db.execute(stmt)
        return list(res.scalars().all())

    @staticmethod
    async def create_habit(db: AsyncSession, user_id: uuid.UUID, name: str, frequency: str = "DAILY") -> ActiveHabit:
        """
        Initialize tracking for a new performance habit.
        """
        habit = ActiveHabit(
            user_id=user_id,
            habit_name=name,
            frequency=frequency,
            target_count=1,
            current_streak=0,
            status="ACTIVE"
        )
        db.add(habit)
        await db.commit()
        await db.refresh(habit)
        return habit

    @staticmethod
    async def complete_habit(db: AsyncSession, habit_id: uuid.UUID) -> Optional[ActiveHabit]:
        """
        Record completion of a single habit event and increment execution streaks.
        """
        stmt = select(ActiveHabit).where(ActiveHabit.id == habit_id)
        res = await db.execute(stmt)
        habit = res.scalars().first()
        
        if not habit:
            return None
            
        now = datetime.utcnow()
        if habit.last_completed:
            # Prevent double logging on same day
            days_diff = (now.date() - habit.last_completed.date()).days
            if days_diff == 0:
                return habit
            elif days_diff == 1:
                habit.current_streak += 1
            else:
                # Reset streak if missed days
                habit.current_streak = 1
        else:
            habit.current_streak = 1
            
        habit.last_completed = now
        await db.commit()
        await db.refresh(habit)
        return habit
        
    @staticmethod
    async def seed_default_habits(db: AsyncSession, user_id: uuid.UUID) -> None:
        """
        Seed default healthy habits for a new trader.
        """
        defaults = [
            "Log all entry reasons in Journal",
            "Set Stop Loss before entering trades",
            "Perform pre-market macro analysis",
            "Take 10m pause after a losing execution"
        ]
        for name in defaults:
            stmt = select(ActiveHabit).where(ActiveHabit.user_id == user_id).where(ActiveHabit.habit_name == name)
            res = await db.execute(stmt)
            if not res.scalars().first():
                habit = ActiveHabit(
                    user_id=user_id,
                    habit_name=name,
                    frequency="DAILY",
                    current_streak=0,
                    status="ACTIVE"
                )
                db.add(habit)
        await db.commit()

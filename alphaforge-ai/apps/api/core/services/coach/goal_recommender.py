import logging
import uuid
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.models.personal_ai_coach import BehaviorGoal

logger = logging.getLogger(__name__)

class GoalRecommendationEngine:
    @staticmethod
    async def recommend_goals(db: AsyncSession, user_id: uuid.UUID, scores: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Suggest tactical behavior/performance goals to address weak categories.
        """
        suggestions = []
        
        # Check active goals to avoid duplicates
        existing_stmt = select(BehaviorGoal).where(BehaviorGoal.user_id == user_id).where(BehaviorGoal.status == "ACTIVE")
        existing_res = await db.execute(existing_stmt)
        active_goal_names = {g.goal_name for g in existing_res.scalars().all()}
        
        # Sizing and Risk gaps
        if scores.get("risk_management_score", 100) < 80:
            sug = {
                "goal_name": "Set Stop Losses on 100% of Trades",
                "category": "RISK",
                "target_value": 100.0,
                "timeframe": "WEEKLY",
                "description": "Establish clear protection orders before execution."
            }
            if sug["goal_name"] not in active_goal_names:
                suggestions.append(sug)
                
            sug2 = {
                "goal_name": "Keep Max Daily Loss Below $200",
                "category": "RISK",
                "target_value": 200.0,
                "timeframe": "DAILY",
                "description": "Risk parameter limit to prevent account drawdown."
            }
            if sug2["goal_name"] not in active_goal_names:
                suggestions.append(sug2)
                
        # Discipline and Consistency gaps
        if scores.get("trading_discipline_score", 100) < 80:
            sug = {
                "goal_name": "Maintain 5-Day Habit Check-in Streak",
                "category": "CONSISTENCY",
                "target_value": 5.0,
                "timeframe": "WEEKLY",
                "description": "Log pre-market checks and post-trade journals every day."
            }
            if sug["goal_name"] not in active_goal_names:
                suggestions.append(sug)
                
        # Entry/Exit quality gaps
        if scores.get("entry_quality_score", 100) < 80 or scores.get("exit_quality_score", 100) < 80:
            sug = {
                "goal_name": "Achieve 60% Entry Accuracy",
                "category": "CONSISTENCY",
                "target_value": 60.0,
                "timeframe": "WEEKLY",
                "description": "Verify entries match rules in setup configuration."
            }
            if sug["goal_name"] not in active_goal_names:
                suggestions.append(sug)
                
        # Default fallback suggestions
        if not suggestions:
            sug = {
                "goal_name": "Achieve $500 Weekly Net Profit",
                "category": "PROFIT",
                "target_value": 500.0,
                "timeframe": "WEEKLY",
                "description": "Maintain controlled profit parameters."
            }
            if sug["goal_name"] not in active_goal_names:
                suggestions.append(sug)
                
        return suggestions

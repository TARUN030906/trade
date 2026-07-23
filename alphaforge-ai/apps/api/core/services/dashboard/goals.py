import logging
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.models.bi_analytics import BIAnalyticsSnapshot # fallback or base schema

logger = logging.getLogger(__name__)

class GoalTrackingService:
    """
    Manages user trading goals lifecycle. Evaluates performance against
    metric targets (e.g. profits, Sharpe ratio, max drawdown, win rate)
    and flags achievements.
    """
    def __init__(self) -> None:
        self._goals_db = {} # fallback in-memory store

    def get_default_goals(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Retrieves goals for a user. Initializes standard baseline goals if none exist.
        """
        uid = str(user_id)
        if uid not in self._goals_db:
            self._goals_db[uid] = [
                {
                    "id": "g_profit_target",
                    "name": "Wealth Accelerator",
                    "metric": "net_profit",
                    "target_value": 15000.0,
                    "current_value": 3420.50,
                    "target_type": "MINIMUM",
                    "status": "IN_PROGRESS",
                    "achieved_at": None,
                    "description": "Accumulate $15,000 in net trading profits."
                },
                {
                    "id": "g_drawdown_limit",
                    "name": "capital_preservation",
                    "metric": "max_drawdown",
                    "target_value": 0.08, # 8% max drawdown
                    "current_value": 0.042, # 4.2% current
                    "target_type": "MAXIMUM",
                    "status": "IN_PROGRESS",
                    "achieved_at": None,
                    "description": "Keep maximum drawdown percentage below 8%."
                },
                {
                    "id": "g_win_rate",
                    "name": "consistent_execution",
                    "metric": "win_rate",
                    "target_value": 0.60,
                    "current_value": 0.65,
                    "target_type": "MINIMUM",
                    "status": "ACHIEVED",
                    "achieved_at": datetime.now(timezone.utc).isoformat(),
                    "description": "Maintain a win rate of 60% or higher."
                }
            ]
        return self._goals_db[uid]

    def evaluate_goals(self, user_id: str, current_metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Updates and evaluates goals status against live calculated metrics.
        """
        goals = self.get_default_goals(user_id)
        updated_goals = []
        for g in goals:
            metric_name = g["metric"]
            if metric_name in current_metrics:
                g["current_value"] = current_metrics[metric_name]
                
                # Check condition
                target = g["target_value"]
                curr = g["current_value"]
                is_achieved = False
                
                if g["target_type"] == "MINIMUM":
                    is_achieved = curr >= target
                elif g["target_type"] == "MAXIMUM":
                    is_achieved = curr <= target
                    
                if is_achieved and g["status"] == "IN_PROGRESS":
                    g["status"] = "ACHIEVED"
                    g["achieved_at"] = datetime.now(timezone.utc).isoformat()
                elif not is_achieved and g["status"] == "ACHIEVED":
                    # For maximum conditions like drawdown, if violated again, switch back
                    g["status"] = "VIOLATED" if g["metric"] == "max_drawdown" else "IN_PROGRESS"
                    g["achieved_at"] = None

            updated_goals.append(g)
        
        self._goals_db[str(user_id)] = updated_goals
        return updated_goals

    def create_custom_goal(
        self,
        user_id: str,
        name: str,
        metric: str,
        target_value: float,
        target_type: str,
        description: str = ""
    ) -> Dict[str, Any]:
        """Creates a custom user-defined performance tracker target."""
        uid = str(user_id)
        goals = self.get_default_goals(user_id)
        new_id = f"g_{uuid.uuid4().hex[:8]}"
        goal = {
            "id": new_id,
            "name": name,
            "metric": metric,
            "target_value": target_value,
            "current_value": 0.0,
            "target_type": target_type,
            "status": "IN_PROGRESS",
            "achieved_at": None,
            "description": description
        }
        goals.append(goal)
        self._goals_db[uid] = goals
        return goal

goal_tracking_service = GoalTrackingService()

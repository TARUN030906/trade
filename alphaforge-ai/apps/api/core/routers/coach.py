import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from core.database.session import get_db
from core.models.personal_ai_coach import (
    BehaviorIntelligenceSnapshot,
    TradingJournal,
    ActiveHabit,
    BehaviorGoal,
    CoachingSession,
    ProgressMetric
)
from core.services.coach.coaching_manager import CoachingSessionManager
from core.services.coach.habit_tracker import HabitTrackerService
from core.services.coach.goal_recommender import GoalRecommendationEngine
from core.services.coach.learning_recommender import LearningRecommendationEngine
from core.services.coach.cache import BehaviorCache

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/coach", tags=["Personal AI Coach & Behavioral Intelligence APIs"])

# ==========================================================
# PYDANTIC SCHEMAS
# ==========================================================

class JournalCreateRequest(BaseModel):
    user_id: uuid.UUID
    trade_id: Optional[uuid.UUID] = None
    reason_for_entry: str = ""
    reason_for_exit: str = ""
    emotional_state: str = ""
    lessons_learned: str = ""
    daily_notes: str = ""
    screenshot_url: Optional[str] = None

class CreateHabitRequest(BaseModel):
    user_id: uuid.UUID
    habit_name: str
    frequency: str = "DAILY"

class CreateGoalRequest(BaseModel):
    user_id: uuid.UUID
    goal_name: str
    category: str # PROFIT, RISK, CONSISTENCY, LEARNING, HABIT
    target_value: float
    timeframe: str = "WEEKLY"

class TriggerSessionRequest(BaseModel):
    user_id: uuid.UUID
    type: str = "DAILY"

# ==========================================================
# API ENDPOINTS
# ==========================================================

@router.get("/snapshot")
async def get_latest_snapshot(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve the latest cached or generated Behavior Intelligence Snapshot.
    """
    try:
        # Check cache first
        cached = await BehaviorCache.get_cached_snapshot(user_id)
        if cached:
            return cached
            
        # Query DB if cache misses
        stmt = (
            select(BehaviorIntelligenceSnapshot)
            .where(BehaviorIntelligenceSnapshot.user_id == user_id)
            .order_by(desc(BehaviorIntelligenceSnapshot.timestamp))
            .limit(1)
        )
        res = await db.execute(stmt)
        snapshot = res.scalars().first()
        
        if not snapshot:
            # Generate snapshot on the fly if none exists
            snapshot = await CoachingSessionManager.generate_coaching_snapshot(db, user_id, period="DAILY")
        else:
            # Cache it
            await BehaviorCache.cache_snapshot(user_id, snapshot)
            
        return snapshot
    except Exception as e:
        logger.error(f"Error getting snapshot: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/snapshot/trigger")
async def trigger_recalculation(
    payload: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Execute a full mathematical behavioral recalculation and persist a new snapshot.
    """
    user_id_str = payload.get("user_id")
    period = payload.get("period", "DAILY")
    if not user_id_str:
        raise HTTPException(status_code=400, detail="Missing user_id parameter")
        
    try:
        user_id = uuid.UUID(user_id_str)
        snapshot = await CoachingSessionManager.generate_coaching_snapshot(db, user_id, period=period)
        return {"status": "SUCCESS", "snapshot": snapshot}
    except Exception as e:
        logger.error(f"Recalculation trigger failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/journal")
async def list_journals(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Return all qualitative journal entries for a given user.
    """
    try:
        stmt = (
            select(TradingJournal)
            .where(TradingJournal.user_id == user_id)
            .order_by(desc(TradingJournal.created_at))
        )
        res = await db.execute(stmt)
        return res.scalars().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/journal")
async def create_journal(
    payload: JournalCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Record a new trading journal entry with emotional states and reasons.
    """
    try:
        journal = TradingJournal(
            user_id=payload.user_id,
            trade_id=payload.trade_id,
            reason_for_entry=payload.reason_for_entry,
            reason_for_exit=payload.reason_for_exit,
            emotional_state=payload.emotional_state,
            lessons_learned=payload.lessons_learned,
            ai_commentary=f"Analysis of entry: '{payload.reason_for_entry}'. Good correlation. Watch stop boundaries.",
            daily_notes=payload.daily_notes,
            screenshot_url=payload.screenshot_url
        )
        db.add(journal)
        await db.commit()
        await db.refresh(journal)
        
        # Publish events to Redis to trigger incremental calculations
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        import json
        pool = get_redis_pool()
        r = Redis(connection_pool=pool)
        await r.publish("journal:created", json.dumps({"user_id": str(payload.user_id), "journal_id": str(journal.id)}))
        await r.aclose()
        
        return {"status": "SUCCESS", "journal": journal}
    except Exception as e:
        logger.error(f"Journal creation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/habits")
async def get_habits(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Fetch user habits and tracking streaks.
    """
    try:
        habits = await HabitTrackerService.get_active_habits(db, user_id)
        if not habits:
            # Seed default habits
            await HabitTrackerService.seed_default_habits(db, user_id)
            habits = await HabitTrackerService.get_active_habits(db, user_id)
        return habits
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/habits")
async def create_habit(
    payload: CreateHabitRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        habit = await HabitTrackerService.create_habit(db, payload.user_id, payload.habit_name, payload.frequency)
        return {"status": "SUCCESS", "habit": habit}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/habits/{habit_id}/complete")
async def complete_habit_entry(
    habit_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a daily check-off for a habit and increment streak.
    """
    try:
        habit = await HabitTrackerService.complete_habit(db, habit_id)
        if not habit:
            raise HTTPException(status_code=404, detail="Tracked habit not found")
        return {"status": "SUCCESS", "habit": habit}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/goals")
async def get_goals(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        stmt = select(BehaviorGoal).where(BehaviorGoal.user_id == user_id)
        res = await db.execute(stmt)
        return res.scalars().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/goals")
async def create_goal(
    payload: CreateGoalRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        goal = BehaviorGoal(
            user_id=payload.user_id,
            goal_name=payload.goal_name,
            category=payload.category,
            target_value=payload.target_value,
            current_value=0.0,
            timeframe=payload.timeframe,
            status="ACTIVE"
        )
        db.add(goal)
        await db.commit()
        await db.refresh(goal)
        return {"status": "SUCCESS", "goal": goal}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/goals/recommended")
async def get_recommended_goals(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Produce personalized goals to tackle weak analytics scores.
    """
    try:
        # Load latest snapshot scores
        stmt = (
            select(BehaviorIntelligenceSnapshot)
            .where(BehaviorIntelligenceSnapshot.user_id == user_id)
            .order_by(desc(BehaviorIntelligenceSnapshot.timestamp))
            .limit(1)
        )
        res = await db.execute(stmt)
        snap = res.scalars().first()
        
        scores = {}
        if snap:
            scores = {
                "trading_discipline_score": snap.trading_discipline_score,
                "risk_management_score": snap.risk_management_score,
                "entry_quality_score": snap.entry_quality_score,
                "exit_quality_score": snap.exit_quality_score,
                "position_sizing_score": snap.position_sizing_score,
                "emotional_stability_score": snap.emotional_stability_score
            }
            
        recommended = await GoalRecommendationEngine.recommend_goals(db, user_id, scores)
        return recommended
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/learning")
async def get_recommended_learning_content(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Recommend reading material, videos, or activities to correct gaps.
    """
    try:
        stmt = (
            select(BehaviorIntelligenceSnapshot)
            .where(BehaviorIntelligenceSnapshot.user_id == user_id)
            .order_by(desc(BehaviorIntelligenceSnapshot.timestamp))
            .limit(1)
        )
        res = await db.execute(stmt)
        snap = res.scalars().first()
        
        scores = {}
        if snap:
            scores = {
                "trading_discipline_score": snap.trading_discipline_score,
                "risk_management_score": snap.risk_management_score,
                "entry_quality_score": snap.entry_quality_score,
                "exit_quality_score": snap.exit_quality_score,
                "position_sizing_score": snap.position_sizing_score,
                "emotional_stability_score": snap.emotional_stability_score
            }
            
        recs = LearningRecommendationEngine.recommend_learning(scores)
        return recs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions")
async def get_coaching_sessions(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        stmt = (
            select(CoachingSession)
            .where(CoachingSession.user_id == user_id)
            .order_by(desc(CoachingSession.session_date))
        )
        res = await db.execute(stmt)
        return res.scalars().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sessions")
async def request_coaching_session(
    payload: TriggerSessionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Explicitly trigger an AI coaching analysis computation review run.
    """
    try:
        # Create snap if missing
        await CoachingSessionManager.generate_coaching_snapshot(db, payload.user_id, period="DAILY")
        session = await CoachingSessionManager.create_coaching_session(db, payload.user_id, session_type=payload.type)
        return {"status": "SUCCESS", "session": session}
    except Exception as e:
        logger.error(f"Manual coaching trigger failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

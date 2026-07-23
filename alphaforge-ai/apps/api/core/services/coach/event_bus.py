import json
import asyncio
import logging
import uuid
from typing import Optional
from redis.asyncio import Redis
from redis_client import get_redis_pool
from database import get_sessionmaker
from core.services.coach.coaching_manager import CoachingSessionManager
from core.services.coach.habit_tracker import HabitTrackerService
from core.models.personal_ai_coach import BehaviorGoal

logger = logging.getLogger(__name__)

coach_event_task: Optional[asyncio.Task] = None
is_running = False

async def start_coach_event_bus():
    """
    Start background listener task subscribing to platform trade and journaling events.
    """
    global is_running, coach_event_task
    if is_running:
        return
        
    is_running = True
    coach_event_task = asyncio.create_task(_subscription_loop())
    logger.info("Personal AI Coach Event Bus started successfully.")

async def stop_coach_event_bus():
    """
    Cancel background event listener task.
    """
    global is_running, coach_event_task
    if not is_running:
        return
        
    is_running = False
    if coach_event_task:
        coach_event_task.cancel()
        try:
            await coach_event_task
        except asyncio.CancelledError:
            pass
        coach_event_task = None
    logger.info("Personal AI Coach Event Bus stopped.")

async def _subscription_loop():
    """
    Subscribes to system events and computes coach updates in response to user actions.
    """
    pool = get_redis_pool()
    redis_conn = Redis(connection_pool=pool)
    pubsub = redis_conn.pubsub()
    
    await pubsub.subscribe("trade:executed", "journal:created", "goal:updated")
    logger.info("Coach Event Bus subscribed to trade:executed, journal:created, and goal:updated.")
    
    session_maker = get_sessionmaker()
    
    try:
        while is_running:
            try:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is None or not message.get("data"):
                    continue
                    
                data = json.loads(message["data"])
                channel = message["channel"].decode("utf-8") if isinstance(message["channel"], bytes) else message["channel"]
                
                logger.info(f"Coach Event Bus received message on {channel}: {data}")
                user_id_str = data.get("user_id")
                if not user_id_str:
                    continue
                    
                user_id = uuid.UUID(user_id_str)
                
                async with session_maker() as db:
                    # 1. Trigger incremental snapshot computation
                    snapshot = await CoachingSessionManager.generate_coaching_snapshot(db, user_id, period="DAILY")
                    
                    # 2. Publish Insight Generated event
                    insight_event = {
                        "user_id": str(user_id),
                        "timestamp": snapshot.timestamp.isoformat(),
                        "strengths": snapshot.top_strengths,
                        "opportunities": snapshot.improvement_opportunities,
                        "coaching_summary": snapshot.coaching_summary
                    }
                    await redis_conn.publish("coach:channel:insight_generated", json.dumps(insight_event))
                    
                    # 3. Publish Learning Plan Updated
                    learning_event = {
                        "user_id": str(user_id),
                        "timestamp": snapshot.timestamp.isoformat(),
                        "recommended_learning_topics": snapshot.recommended_learning_topics
                    }
                    await redis_conn.publish("coach:channel:learning_updated", json.dumps(learning_event))
                    
                    # 4. Handle specific channel triggers
                    if channel == "trade:executed":
                        # If a trade occurs, check off default goals/habits
                        await HabitTrackerService.seed_default_habits(db, user_id)
                        
                    elif channel == "journal:created":
                        # Created daily session
                        await CoachingSessionManager.create_coaching_session(db, user_id, session_type="DAILY")
                        
                    elif channel == "goal:updated":
                        # Check achievements and publish
                        goal_id = data.get("goal_id")
                        if goal_id:
                            stmt = select(BehaviorGoal).where(BehaviorGoal.id == uuid.UUID(goal_id))
                            res = await db.execute(stmt)
                            goal = res.scalars().first()
                            
                            if goal and goal.current_value >= goal.target_value and goal.status == "ACTIVE":
                                goal.status = "ACHIEVED"
                                await db.commit()
                                
                                goal_event = {
                                    "user_id": str(user_id),
                                    "goal_id": str(goal.id),
                                    "goal_name": goal.goal_name,
                                    "category": goal.category,
                                    "timestamp": datetime.utcnow().isoformat()
                                }
                                await redis_conn.publish("coach:channel:goal_achieved", json.dumps(goal_event))
                                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in Coach Event Bus event loop: {e}", exc_info=True)
                await asyncio.sleep(1.0)
    finally:
        await pubsub.unsubscribe()
        await redis_conn.aclose()

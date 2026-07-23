import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Body, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.services.dashboard.command_center import command_center_service
from core.services.dashboard.goals import goal_tracking_service
from core.models.bi_analytics import DashboardSnapshotModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/dashboard", tags=["Personal Command Center APIs"])

# ==========================================================
# PYDANTIC SCHEMAS
# ==========================================================

class SaveLayoutRequest(BaseModel):
    user_id: uuid.UUID
    name: str = "Command Page"
    layout_grid: Dict[str, Any] = Field(default_factory=dict)
    widgets: List[Dict[str, Any]] = Field(default_factory=list)

class CreateGoalRequest(BaseModel):
    user_id: uuid.UUID
    name: str
    metric: str
    target_value: float
    target_type: str = "MINIMUM" # MINIMUM or MAXIMUM
    description: str = ""

# ==========================================================
# REST API ENDPOINTS
# ==========================================================

@router.get("/snapshot", response_model=Dict[str, Any])
async def get_dashboard_snapshot(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves the fully consolidated command center snapshot containing P&L,
    scores, active alerts, AI recommendations, and layouts.
    """
    try:
        data = await command_center_service.compile_unified_center(db, user_id)
        return data
    except Exception as e:
        logger.error(f"Error compiling dashboard snapshot: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed compilation: {str(e)}")

@router.post("/layout")
async def save_dashboard_layout(
    payload: SaveLayoutRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Saves or modifies the layout positions and widgets configuration for a user.
    """
    try:
        cfg = await command_center_service.config.save_user_layout(
            db=db,
            user_id=payload.user_id,
            name=payload.name,
            layout_grid=payload.layout_grid,
            widgets_data=payload.widgets
        )
        return {"status": "SUCCESS", "layout": cfg}
    except Exception as e:
        logger.error(f"Error saving dashboard layout: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to save layout: {str(e)}")

@router.get("/layout")
async def get_dashboard_layout(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves the user's saved layout configuration and active list of widgets.
    """
    try:
        cfg = await command_center_service.config.get_user_dashboard(db, user_id)
        if not cfg:
            return {
                "dashboard_id": "default_center",
                "name": "Default Command Center",
                "layout_grid": {},
                "widgets": []
            }
        return cfg
    except Exception as e:
        logger.error(f"Error retrieving dashboard layout: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch layout: {str(e)}")

@router.get("/recommendations")
async def get_ai_recommendations(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves list of active trade signals and predictions compiled for Decision Intelligence.
    """
    try:
        center = await command_center_service.compile_unified_center(db, user_id)
        return {"recommendations": center.get("recommendations", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_prioritized_alerts(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves active alerts filtered and categorized by levels of criticality.
    """
    try:
        center = await command_center_service.compile_unified_center(db, user_id)
        return {"alerts": center.get("alerts", {})}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/goals")
async def get_trading_goals(
    user_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    List all default and custom configured goals with target versus current values.
    """
    try:
        center = await command_center_service.compile_unified_center(db, user_id)
        return {"goals": center.get("goals", [])}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/goals")
async def create_user_goal(
    payload: CreateGoalRequest
):
    """
    Creates a new custom trading goal target.
    """
    try:
        goal = goal_tracking_service.create_custom_goal(
            user_id=str(payload.user_id),
            name=payload.name,
            metric=payload.metric,
            target_value=payload.target_value,
            target_type=payload.target_type,
            description=payload.description
        )
        return {"status": "SUCCESS", "goal": goal}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================================
# WEBSOCKET STREAMING ROUTE
# ==========================================================

@router.websocket("/ws/{user_id}")
async def dashboard_websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket stream handler providing instant metrics refreshes and incremental updates.
    """
    await websocket.accept()
    command_center_service.streaming.register_client(user_id, websocket)
    logger.info(f"WebSocket client registered for dashboard streaming: User ID {user_id}")
    
    # Start background pubsub subscriber task
    from redis_client import get_redis_pool
    from redis.asyncio import Redis
    import asyncio
    
    pool = get_redis_pool()
    redis_conn = Redis(connection_pool=pool)
    pubsub = redis_conn.pubsub()
    
    async def pubsub_listener():
        try:
            await pubsub.subscribe(f"dashboard:updated:{user_id}", f"alert:triggered:{user_id}")
            while True:
                # Read message with a short timeout to check loop flag
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=0.5)
                if message and message.get("data"):
                    import json
                    try:
                        payload = json.loads(message["data"])
                        await websocket.send_json(payload)
                    except Exception as e:
                        logger.error(f"Error parsing pubsub payload: {e}")
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in pubsub listener for {user_id}: {e}")
        finally:
            await pubsub.unsubscribe()
            await redis_conn.aclose()

    listener_task = asyncio.create_task(pubsub_listener())

    try:
        # Push initial snapshot compilation on connect
        from database import get_sessionmaker
        session_maker = get_sessionmaker()
        async with session_maker() as db:
            initial_data = await command_center_service.compile_unified_center(db, uuid.UUID(user_id))
            await websocket.send_json({"event": "connected", "data": initial_data})
            
        while True:
            # Keep connection alive; look out for client inputs
            message = await websocket.receive_text()
            # Respond to ping or request updates
            if message == "ping":
                await websocket.send_text("pong")
            elif message == "refresh":
                async with session_maker() as db:
                    refreshed = await command_center_service.compile_unified_center(db, uuid.UUID(user_id))
                    # compile_unified_center already streams updates, but send to requester directly too
                    await websocket.send_json({"event": "refreshed", "data": refreshed})
    except WebSocketDisconnect:
        logger.info(f"WebSocket connection closed by client: User ID {user_id}")
    except Exception as e:
        logger.error(f"WebSocket connection error on User {user_id}: {e}", exc_info=True)
    finally:
        listener_task.cancel()
        command_center_service.streaming.remove_client(user_id, websocket)


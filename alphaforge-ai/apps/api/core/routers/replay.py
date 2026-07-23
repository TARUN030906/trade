import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis
from pydantic import BaseModel

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.services.replay_service import ReplayService, ACTIVE_REPLAYS

router = APIRouter(prefix="/replay", tags=["Market Replay"])

# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------
class SessionCreateRequest(BaseModel):
    workspace_id: uuid.UUID
    name: str
    start_time: datetime
    end_time: datetime
    speed: float = 1.0
    symbol: str = "NIFTY"

class ClockControlRequest(BaseModel):
    action: str  # play, pause, step_forward, step_backward, seek
    speed: Optional[float] = None
    seek_to: Optional[datetime] = None

class BookmarkCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    timestamp: datetime

class CheckpointCreateRequest(BaseModel):
    market_state: Optional[Dict[str, Any]] = None
    technical_analysis_state: Optional[Dict[str, Any]] = None
    pattern_state: Optional[Dict[str, Any]] = None
    market_regime_state: Optional[Dict[str, Any]] = None
    news_state: Optional[Dict[str, Any]] = None
    portfolio_state: Optional[Dict[str, Any]] = None
    strategy_state: Optional[Dict[str, Any]] = None
    alert_state: Optional[Dict[str, Any]] = None
    session_metadata: Optional[Dict[str, Any]] = None

class BranchRequest(BaseModel):
    branch_name: str


# ---------------------------------------------------------------------------
# REST Endpoints
# ---------------------------------------------------------------------------

@router.post("/sessions", status_code=status.HTTP_201_CREATED)
async def create_replay_session(
    payload: SessionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = ReplayService(db, redis_client)
    session = await service.create_session(
        workspace_id=payload.workspace_id,
        name=payload.name,
        start_time=payload.start_time,
        end_time=payload.end_time,
        created_by=current_user.id,
        speed=payload.speed,
        additional_metadata={"symbol": payload.symbol}
    )
    await db.commit()
    return {
        "id": str(session.id),
        "workspace_id": str(session.workspace_id),
        "name": session.name,
        "start_time": session.start_time.isoformat(),
        "end_time": session.end_time.isoformat(),
        "speed": session.speed,
        "status": session.status,
        "virtual_time": session.virtual_time.isoformat() if session.virtual_time else None
    }


@router.post("/sessions/{session_id}/clock")
async def control_replay_clock(
    session_id: uuid.UUID,
    payload: ClockControlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = ReplayService(db, redis_client)
    res = await service.control_clock(
        session_id=session_id,
        action=payload.action,
        speed=payload.speed,
        seek_to=payload.seek_to
    )
    await db.commit()
    return res


@router.post("/sessions/{session_id}/checkpoints", status_code=status.HTTP_201_CREATED)
async def create_checkpoint(
    session_id: uuid.UUID,
    payload: CheckpointCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    session = await service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Replay session not found.")

    virtual_ts = session.virtual_time or session.start_time
    # Retrieve clock info if active in-memory
    speed = session.speed
    if session_id in ACTIVE_REPLAYS:
        virtual_ts = ACTIVE_REPLAYS[session_id]["clock"].virtual_time
        speed = ACTIVE_REPLAYS[session_id]["clock"].speed
        if not isinstance(speed, float):
            speed = 100.0

    snapshot = await service.checkpoints.create_checkpoint(
        session_id=session_id,
        virtual_timestamp=virtual_ts,
        playback_speed=speed,
        market_state=payload.market_state,
        technical_analysis_state=payload.technical_analysis_state,
        pattern_state=payload.pattern_state,
        market_regime_state=payload.market_regime_state,
        news_state=payload.news_state,
        portfolio_state=payload.portfolio_state,
        strategy_state=payload.strategy_state,
        alert_state=payload.alert_state,
        session_metadata=payload.session_metadata
    )
    await db.commit()
    return {
        "checkpoint_id": str(snapshot.id),
        "session_id": str(snapshot.session_id),
        "virtual_timestamp": snapshot.virtual_timestamp.isoformat(),
        "playback_speed": snapshot.playback_speed
    }


@router.post("/checkpoints/{checkpoint_id}/restore")
async def restore_checkpoint(
    checkpoint_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    snapshot = await service.checkpoints.restore_state(checkpoint_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Checkpoint State Snapshot not found.")

    # Apply restore to DB profile
    session = await service.get_session(snapshot.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Associated Replay session not found.")
    
    session.virtual_time = snapshot.virtual_timestamp
    session.speed = snapshot.playback_speed
    db.add(session)
    await db.commit()

    # Synchronize inside active clock registries if playing
    if snapshot.session_id in ACTIVE_REPLAYS:
        ACTIVE_REPLAYS[snapshot.session_id]["clock"].seek_to(snapshot.virtual_timestamp)
        ACTIVE_REPLAYS[snapshot.session_id]["clock"].set_speed(snapshot.playback_speed)
        ACTIVE_REPLAYS[snapshot.session_id]["timeline"].seek_to(snapshot.virtual_timestamp)

    return {
        "message": "Checkpoint state restored successfully.",
        "session_id": str(session.id),
        "virtual_time": session.virtual_time.isoformat(),
        "speed": session.speed
    }


@router.post("/checkpoints/{checkpoint_id}/branch", status_code=status.HTTP_201_CREATED)
async def branch_replay_session(
    checkpoint_id: uuid.UUID,
    payload: BranchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    try:
        branch = await service.branch_replay(
            checkpoint_id=checkpoint_id,
            branch_name=payload.branch_name,
            created_by=current_user.id
        )
        await db.commit()
        return {
            "branch_id": str(branch.id),
            "name": branch.name,
            "virtual_time": branch.virtual_time.isoformat() if branch.virtual_time else None
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/sessions/{session_id}/bookmarks", status_code=status.HTTP_201_CREATED)
async def create_session_bookmark(
    session_id: uuid.UUID,
    payload: BookmarkCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    bk = await service.bookmarks.create_bookmark(
        session_id=session_id,
        name=payload.name,
        description=payload.description,
        timestamp=payload.timestamp
    )
    await db.commit()
    return {
        "id": str(bk.id),
        "name": bk.name,
        "timestamp": bk.timestamp.isoformat()
    }


@router.get("/sessions/{session_id}/bookmarks")
async def list_session_bookmarks(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    bookmarks = await service.bookmarks.list_bookmarks(session_id)
    return [
        {
            "id": str(b.id),
            "name": b.name,
            "description": b.description,
            "timestamp": b.timestamp.isoformat()
        }
        for b in bookmarks
    ]


@router.get("/sessions/{session_id}/timeline")
async def get_session_timeline(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = ReplayService(db)
    session = await service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Replay session not found.")
    
    symbol = session.additional_metadata.get("symbol", "NIFTY") if session.additional_metadata else "NIFTY"
    events = await service.loader.load_timeline_events(symbol, session.start_time, session.end_time)
    
    return [
        {
            "timestamp": ev["timestamp"].isoformat(),
            "event_type": ev["event_type"],
            "data": ev["data"]
        }
        for ev in events
    ]

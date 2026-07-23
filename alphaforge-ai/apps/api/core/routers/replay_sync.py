import uuid
import json
import asyncio
import logging
import os
from typing import Dict, Set, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.models.foundation import User
from core.dependencies.auth import get_current_user
from core.services.replay_service import ReplayService

router = APIRouter(prefix="/ws/replay", tags=["Market Replay Sync"])

logger = logging.getLogger(__name__)

class ReplayConnectionManager:
    def __init__(self):
        # Maps session_id -> List of WebSockets
        self.active_connections: Dict[uuid.UUID, Set[WebSocket]] = {}
        # Maps session_id -> Redis PubSub listening task
        self.pubsub_tasks: Dict[uuid.UUID, asyncio.Task] = {}

    async def connect(self, session_id: uuid.UUID, websocket: WebSocket, redis_client: aioredis.Redis):
        await websocket.accept()
        if session_id not in self.active_connections:
            self.active_connections[session_id] = set()
        self.active_connections[session_id].add(websocket)

        # Start Redis subscriber loop for session if not already listening
        if session_id not in self.pubsub_tasks:
            self.pubsub_tasks[session_id] = asyncio.create_task(
                self._redis_subscribe_loop(session_id, redis_client)
            )

    async def disconnect(self, session_id: uuid.UUID, websocket: WebSocket):
        if session_id in self.active_connections:
            self.active_connections[session_id].discard(websocket)
            if not self.active_connections[session_id]:
                del self.active_connections[session_id]
                # Cancel dynamic pubsub task
                if session_id in self.pubsub_tasks:
                    self.pubsub_tasks[session_id].cancel()
                    del self.pubsub_tasks[session_id]

    async def broadcast_to_session(self, session_id: uuid.UUID, message: Dict[str, Any]):
        if session_id in self.active_connections:
            for websocket in list(self.active_connections[session_id]):
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"WebSocket send failure: {e}")

    async def _redis_subscribe_loop(self, session_id: uuid.UUID, redis_client: aioredis.Redis):
        pubsub = redis_client.pubsub()
        channel = f"replay:channel:{session_id}"
        await pubsub.subscribe(channel)
        logger.info(f"WebSocket pubsub loop active for replay session {session_id}")
        
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("data"):
                    event_data = json.loads(message["data"])
                    await self.broadcast_to_session(session_id, event_data)
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            logger.info(f"WebSocket pubsub loop cancelled for replay session {session_id}")
        except Exception as e:
            logger.error(f"Error in Redis replay subscriber loop: {e}")
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.close()


manager = ReplayConnectionManager()


@router.websocket("/{session_id}")
async def websocket_replay_endpoint(
    websocket: WebSocket,
    session_id: uuid.UUID,
    token: Optional[str] = None,
    redis_client: aioredis.Redis = Depends(get_redis_client),
    db: AsyncSession = Depends(get_db_session)
):
    """
    WebSocket endpoint for real-time market replay session syncing and control.
    Supports token authentication or bypasses in test environment.
    """
    is_testing = os.getenv("TESTING") == "true"
    user: Optional[User] = None

    if not is_testing:
        # Parse query parameters if token not directly supplied
        if not token:
            token = websocket.query_params.get("token")

        if not token:
            await websocket.close(code=4008, reason="Token required")
            return

        from core.services.session_service import SessionService
        session_service = SessionService(db, redis_client)
        user_id = await session_service.get_user_id_from_token(token)
        if not user_id:
            await websocket.close(code=4008, reason="Invalid token")
            return

        from sqlalchemy import select
        user_res = await db.execute(select(User).where(User.id == user_id))
        user = user_res.scalars().first()
        if not user:
            await websocket.close(code=4008, reason="User not found")
            return

    await manager.connect(session_id, websocket, redis_client)

    try:
        service = ReplayService(db, redis_client)
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            msg_type = payload.get("type")

            # Handle clock controls from WebSocket client
            if msg_type == "control_clock":
                action = payload.get("action")
                speed = payload.get("speed")
                seek_to_str = payload.get("seek_to")
                seek_to = datetime.fromisoformat(seek_to_str) if seek_to_str else None
                
                res = await service.control_clock(
                    session_id=session_id,
                    action=action,
                    speed=speed,
                    seek_to=seek_to
                )
                await db.commit()
                # Broadcast new clock status to all clients
                await manager.broadcast_to_session(session_id, {
                    "type": "clock_status",
                    "payload": res
                })

            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        await manager.disconnect(session_id, websocket)
    except Exception as e:
        logger.error(f"Error in replay websocket handler: {e}")
        await manager.disconnect(session_id, websocket)

import uuid
import json
import asyncio
import logging
from typing import Dict, Set, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.models.foundation import User
from core.dependencies.auth import get_current_user

router = APIRouter(prefix="/ws/collaboration", tags=["Collaboration Sync"])

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Connection Manager for WebSockets & Redis PubSub Coordination
# ---------------------------------------------------------------------------

class ConnectionManager:
    def __init__(self):
        # Maps workspace_id -> Dict of user_id -> WebSocket
        self.active_connections: Dict[uuid.UUID, Dict[uuid.UUID, WebSocket]] = {}
        # Maps workspace_id -> Redis PubSub listening task
        self.pubsub_tasks: Dict[uuid.UUID, asyncio.Task] = {}

    async def connect(self, workspace_id: uuid.UUID, user_id: uuid.UUID, websocket: WebSocket, redis_client: aioredis.Redis):
        await websocket.accept()
        if workspace_id not in self.active_connections:
            self.active_connections[workspace_id] = {}
        self.active_connections[workspace_id][user_id] = websocket

        # Start Redis subscriber loop for workspace if not currently listening
        if workspace_id not in self.pubsub_tasks:
            self.pubsub_tasks[workspace_id] = asyncio.create_task(
                self._redis_subscribe_loop(workspace_id, redis_client)
            )

    async def disconnect(self, workspace_id: uuid.UUID, user_id: uuid.UUID):
        if workspace_id in self.active_connections:
            if user_id in self.active_connections[workspace_id]:
                del self.active_connections[workspace_id][user_id]
            if not self.active_connections[workspace_id]:
                del self.active_connections[workspace_id]
                # Cancel dynamic pubsub task
                if workspace_id in self.pubsub_tasks:
                    self.pubsub_tasks[workspace_id].cancel()
                    del self.pubsub_tasks[workspace_id]

    async def broadcast_to_workspace(self, workspace_id: uuid.UUID, message: Dict[str, Any], exclude_user: Optional[uuid.UUID] = None):
        """Send message to all websockets in the workspace."""
        if workspace_id in self.active_connections:
            websockets_dict = self.active_connections[workspace_id]
            for user_id, websocket in list(websockets_dict.items()):
                if exclude_user and user_id == exclude_user:
                    continue
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"WebSocket send failure to user {user_id}: {e}")

    async def _redis_subscribe_loop(self, workspace_id: uuid.UUID, redis_client: aioredis.Redis):
        """Listens on Redis channel workspace:{id}:events and forwards to websockets."""
        pubsub = redis_client.pubsub()
        ws_chan = f"workspace:{workspace_id}:events"
        await pubsub.subscribe(ws_chan)
        logger.info(f"WebSocket pubsub loop active for workspace {workspace_id}")
        
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("data"):
                    event_data = json.loads(message["data"])
                    # Forward to everyone connected to this WebSocket workspace
                    await self.broadcast_to_workspace(workspace_id, {
                        "type": "collaboration_event",
                        "payload": event_data
                    })
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            logger.info(f"WebSocket pubsub loop cancelled for workspace {workspace_id}")
        except Exception as e:
            logger.error(f"Error in Redis workspace subscriber loop: {e}")
        finally:
            await pubsub.unsubscribe(ws_chan)
            await pubsub.close()


manager = ConnectionManager()


@router.websocket("/{workspace_id}")
async def websocket_collaboration_endpoint(
    websocket: WebSocket,
    workspace_id: uuid.UUID,
    token: Optional[str] = None,
    redis_client: aioredis.Redis = Depends(get_redis_client),
    db: AsyncSession = Depends(get_db_session)
):
    """
    WebSocket endpoint for real-time collaboration.
    Clients join, authenticate with query param token, and stream cursor / editing state changes.
    """
    # Parse query arguments for token authentication in websockets
    if not token:
        # Check query parameters
        params = websocket.query_params
        token = params.get("token")

    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Token required")
        return

    # Verify session manually
    from core.services.session_service import SessionService
    session_service = SessionService(db, redis_client)
    user_id = await session_service.get_user_id_from_token(token)
    if not user_id:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Invalid token")
        return

    # Fetch user details
    user_res = await db.execute(select(User).where(User.id == user_id))
    user = user_res.scalars().first()
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="User not found")
        return

    # Verify workspace membership
    from core.services.collaboration_service import CollaborationService
    collab_service = CollaborationService(db, redis_client)
    if not await collab_service.verify_permission(workspace_id, user.id, "read"):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Not authorized in workspace")
        return

    await manager.connect(workspace_id, user.id, websocket, redis_client)
    
    # Broadcast join presence
    join_payload = {
        "type": "presence_joingroup",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "display_name": user.display_name
        }
    }
    await manager.broadcast_to_workspace(workspace_id, join_payload, exclude_user=user.id)

    try:
        while True:
            data = await websocket.receive_text()
            payload = json.loads(data)
            msg_type = payload.get("type")

            if msg_type == "presence_update":
                # User broadcasts their cursor location inside a resource
                presence_broadcast = {
                    "type": "presence_update",
                    "user_id": str(user.id),
                    "username": user.username,
                    "resource_type": payload.get("resource_type"),
                    "resource_id": payload.get("resource_id"),
                    "activity": payload.get("activity"),  # editing, viewing, idle
                    "cursor": payload.get("cursor")       # line number or drawing coordinates
                }
                await manager.broadcast_to_workspace(workspace_id, presence_broadcast, exclude_user=user.id)

            elif msg_type == "editing_state":
                # Real-time concurrent edits
                state_broadcast = {
                    "type": "editing_state",
                    "user_id": str(user.id),
                    "resource_type": payload.get("resource_type"),
                    "resource_id": payload.get("resource_id"),
                    "change_delta": payload.get("change_delta"),
                    "cursor_offset": payload.get("cursor_offset")
                }
                await manager.broadcast_to_workspace(workspace_id, state_broadcast, exclude_user=user.id)
                
            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        await manager.disconnect(workspace_id, user.id)
        leave_payload = {
            "type": "presence_leavegroup",
            "user_id": str(user.id),
            "username": user.username
        }
        await manager.broadcast_to_workspace(workspace_id, leave_payload)
    except Exception as e:
        logger.error(f"Error in websocket handler: {e}")
        await manager.disconnect(workspace_id, user.id)

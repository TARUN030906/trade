import uuid
import json
import asyncio
import logging
from typing import Dict, Set, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
import redis.asyncio as aioredis

from redis_client import get_redis_client

router = APIRouter(prefix="/ws/risk", tags=["Risk Live Sync"])

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Connection Manager for WebSockets & Redis PubSub Coordination
# ---------------------------------------------------------------------------

class RiskConnectionManager:
    def __init__(self):
        # Maps workspace_id -> Dict of client_id -> WebSocket
        self.active_connections: Dict[uuid.UUID, Dict[uuid.UUID, WebSocket]] = {}
        # Maps workspace_id -> Redis PubSub listening task
        self.pubsub_tasks: Dict[uuid.UUID, asyncio.Task] = {}

    async def connect(self, workspace_id: uuid.UUID, client_id: uuid.UUID, websocket: WebSocket, redis_client: aioredis.Redis):
        await websocket.accept()
        if workspace_id not in self.active_connections:
            self.active_connections[workspace_id] = {}
        self.active_connections[workspace_id][client_id] = websocket

        # Start Redis subscriber loop for workspace if not currently listening
        if workspace_id not in self.pubsub_tasks:
            self.pubsub_tasks[workspace_id] = asyncio.create_task(
                self._redis_subscribe_loop(workspace_id, redis_client)
            )
            logger.info(f"Started Redis Risk PubSub listener for workspace {workspace_id}")

    def disconnect(self, workspace_id: uuid.UUID, client_id: uuid.UUID):
        if workspace_id in self.active_connections:
            if client_id in self.active_connections[workspace_id]:
                del self.active_connections[workspace_id][client_id]
            
            # Clean up empty workspace structures
            if not self.active_connections[workspace_id]:
                del self.active_connections[workspace_id]
                # Cancel Redis PubSub task
                if workspace_id in self.pubsub_tasks:
                    self.pubsub_tasks[workspace_id].cancel()
                    del self.pubsub_tasks[workspace_id]
                    logger.info(f"Stopped Redis Risk PubSub listener for workspace {workspace_id}")

    async def _redis_subscribe_loop(self, workspace_id: uuid.UUID, redis_client: aioredis.Redis):
        pubsub = redis_client.pubsub()
        chan = f"risk:channel:{workspace_id}"
        await pubsub.subscribe(chan)

        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message["type"] == "message":
                    payload = message["data"]
                    if isinstance(payload, bytes):
                        payload = payload.decode("utf-8")
                    
                    # Distribute payload to all active WS client connections under this workspace
                    if workspace_id in self.active_connections:
                        dead_clients = []
                        for client_id, ws in self.active_connections[workspace_id].items():
                            try:
                                await ws.send_text(payload)
                            except Exception:
                                dead_clients.append(client_id)
                        
                        # Cleanup any broken connections
                        for client_id in dead_clients:
                            self.disconnect(workspace_id, client_id)
                await asyncio.sleep(0.01)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(chan)
        except Exception as e:
            logger.error(f"Error in Redis Risk subscribe loop: {str(e)}")
            await pubsub.unsubscribe(chan)


manager = RiskConnectionManager()

# ---------------------------------------------------------------------------
# WebSocket Endpoint Router
# ---------------------------------------------------------------------------

@router.websocket("")
async def websocket_risk_stream(
    websocket: WebSocket,
    workspace_id: str,
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    try:
        w_id = uuid.UUID(workspace_id)
    except ValueError:
        await websocket.close(code=4000, reason="Invalid Workspace UUID")
        return

    client_id = uuid.uuid4()
    await manager.connect(w_id, client_id, websocket, redis_client)

    try:
        while True:
            # Maintain connection, handle client pings / incoming triggers
            data = await websocket.receive_text()
            # Simple Echo / Ping back
            await websocket.send_text(json.dumps({"event": "ping", "data": "pong"}))
    except WebSocketDisconnect:
        manager.disconnect(w_id, client_id)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(w_id, client_id)

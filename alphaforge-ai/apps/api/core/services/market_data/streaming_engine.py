import json
import asyncio
import logging
from typing import Dict, Set, Any, Optional
from fastapi import WebSocket, WebSocketDisconnect
from redis.asyncio import Redis
from redis_client import get_redis_pool

logger = logging.getLogger(__name__)

class StreamingEngine:
    """
    Manages client WebSocket loops, manages symbol subscriptions,
    consumes messages from Redis Pub/Sub channels (ticks & candles), and transmits updates to clients.
    Implements backpressure queue dropping and keep-alive heartbeats.
    """
    def __init__(self, queue_max_size: int = 1000, heartbeat_interval: float = 30.0):
        self.queue_max_size = queue_max_size
        self.heartbeat_interval = heartbeat_interval
        
        # Mapping of WebSocket connections to their active sub symbol sets
        # Format: { websocket: { "exchange:symbol", ... } }
        self._subscriptions: Dict[WebSocket, Set[str]] = {}
        
        # Message queue per socket for backpressure handling
        self._queues: Dict[WebSocket, asyncio.Queue] = {}
        
        # Background tasks
        self._redis_tick_task: Optional[asyncio.Task] = None
        self._redis_candle_task: Optional[asyncio.Task] = None
        self._heartbeat_tasks: Dict[WebSocket, asyncio.Task] = {}
        
        self._redis_pool = get_redis_pool()

    async def start(self):
        """
        Subscribes to Redis PubSub channels and starts message dispatch consumer tasks.
        """
        self._redis_tick_task = asyncio.create_task(self._redis_consumer_loop("market:channel:ticks"))
        self._redis_candle_task = asyncio.create_task(self._redis_consumer_loop("market:channel:candles"))
        logger.info("StreamingEngine pubsub consumers started.")

    async def register(self, websocket: WebSocket):
        """
        Registers new WebSocket client and initializes its message queue and heartbeat.
        """
        await websocket.accept()
        self._subscriptions[websocket] = set()
        self._queues[websocket] = asyncio.Queue(maxsize=self.queue_max_size)
        
        # Spawn write client sender loop
        sender_task = asyncio.create_task(self._client_sender_loop(websocket))
        self._heartbeat_tasks[websocket] = sender_task
        
        logger.info(f"WebSocket client registered. Current active clients: {len(self._subscriptions)}")

    async def unregister(self, websocket: WebSocket):
        """
        Unregisters client, cleans subscriptions, and stops writing tasks.
        """
        if websocket in self._subscriptions:
            del self._subscriptions[websocket]
            
        if websocket in self._queues:
            del self._queues[websocket]
            
        sender_task = self._heartbeat_tasks.pop(websocket, None)
        if sender_task:
            sender_task.cancel()
            try:
                await sender_task
            except asyncio.CancelledError:
                pass
                
        logger.info(f"WebSocket client disconnected. Current active clients: {len(self._subscriptions)}")

    async def handle_message(self, websocket: WebSocket, text_data: str):
        """
        Handles incoming requests from clients (sub/unsub commands).
        """
        try:
            data = json.loads(text_data)
            action = data.get("action")  # subscribe, unsubscribe, ping
            symbols = data.get("symbols", [])  # list of exchange:symbol strings (e.g. NSE:RELIANCE)
            
            if action == "subscribe":
                for sym in symbols:
                    self._subscriptions[websocket].add(sym.upper())
                logger.info(f"Client subscribed to: {symbols}")
                await websocket.send_json({"type": "subscribed", "symbols": list(self._subscriptions[websocket])})
                
            elif action == "unsubscribe":
                for sym in symbols:
                    sym_upper = sym.upper()
                    if sym_upper in self._subscriptions[websocket]:
                        self._subscriptions[websocket].remove(sym_upper)
                logger.info(f"Client unsubscribed from: {symbols}")
                await websocket.send_json({"type": "unsubscribed", "symbols": list(self._subscriptions[websocket])})
                
            elif action == "ping":
                await websocket.send_json({"type": "pong"})
                
        except json.JSONDecodeError:
            await websocket.send_json({"type": "error", "message": "Invalid JSON format"})
        except Exception as e:
            logger.error(f"Error handling socket client message: {str(e)}", exc_info=True)

    async def _client_sender_loop(self, websocket: WebSocket):
        """
        Reads from WebSocket connection queue and sends message payloads to the client.
        Keeps alive using periodic pings when queue is idle.
        """
        queue = self._queues[websocket]
        try:
            while True:
                try:
                    # Wait for message with heartbeat timeout
                    msg = await asyncio.wait_for(queue.get(), timeout=self.heartbeat_interval)
                    await websocket.send_text(msg)
                    queue.task_done()
                except asyncio.TimeoutError:
                    # Stale connection ping
                    await websocket.send_json({"type": "ping"})
        except asyncio.CancelledError:
            pass
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"Error in client sender loop: {str(e)}")
        finally:
            await self.unregister(websocket)

    async def _redis_consumer_loop(self, channel_name: str):
        """
        Consumes messages from Redis pubsub channel and pushes them to matching client queues.
        """
        redis_client = Redis(connection_pool=self._redis_pool)
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(channel_name)
        
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is None:
                    continue
                
                data_str = message["data"].decode("utf-8")
                data = json.loads(data_str)
                
                symbol = data.get("symbol")
                exchange = data.get("exchange")
                match_key = f"{exchange}:{symbol}".upper()
                
                # Check which connections are subscribed to this instrument key
                for ws, sub_set in self._subscriptions.items():
                    if match_key in sub_set:
                        queue = self._queues.get(ws)
                        if queue:
                            try:
                                queue.put_nowait(data_str)
                            except asyncio.QueueFull:
                                # Backpressure action: Drop oldest message to enqueue latest update
                                try:
                                    queue.get_nowait()
                                    queue.task_done()
                                    queue.put_nowait(data_str)
                                except Exception:
                                    pass
                                logger.warning(f"WebSocket client queue full. Dropped message for backpressure: {match_key}")
                                
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in Redis pubsub loop for {channel_name}: {str(e)}", exc_info=True)
        finally:
            await pubsub.unsubscribe(channel_name)
            await pubsub.close()
            await redis_client.aclose()

    async def stop(self):
        # Stop background tasks
        if self._redis_tick_task:
            self._redis_tick_task.cancel()
        if self._redis_candle_task:
            self._redis_candle_task.cancel()
            
        # Cancel all active sender loops
        for ws, task in list(self._heartbeat_tasks.items()):
            task.cancel()
            
        await asyncio.gather(
            self._redis_tick_task, self._redis_candle_task,
            *self._heartbeat_tasks.values(),
            return_exceptions=True
        )
        
        self._subscriptions.clear()
        self._queues.clear()
        self._heartbeat_tasks.clear()
        logger.info("StreamingEngine stopped.")

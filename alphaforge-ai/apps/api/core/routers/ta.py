"""
Technical Analysis API Router.
Exposes REST endpoints and WebSockets for streaming calculated technical indicators and signal events.
"""
import json
import asyncio
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, HTTPException, status
from redis.asyncio import Redis
from redis_client import get_redis_pool, get_redis_client
from core.dependencies.auth import get_current_active_user
from core.services.ta.pipeline import INDICATOR_REGISTRY
from core.services.ta.event_bus import ta_pipeline_instance

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/workspace/ta", tags=["Technical Analysis"])

@router.get("/registry")
async def get_registry(current_user = Depends(get_current_active_user)):
    """
    Exposes the registered indicators, their categories and default configuration parameters.
    """
    return INDICATOR_REGISTRY

@router.get("/indicators")
async def get_latest_indicators(
    symbol: str = Query(..., description="Ticker symbol, e.g. RELIANCE"),
    timeframe: str = Query("1m", description="Candle timeframe, e.g. 1m, 5m, 1h, 1d"),
    current_user = Depends(get_current_active_user)
):
    """
    Fetch the latest calculated indicators snapshot.
    """
    results = ta_pipeline_instance.get_latest_indicators(symbol, timeframe)
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No indicators calculations found for {symbol} on {timeframe}. Ensure market feed is active."
        )
    return results

@router.websocket("/stream")
async def stream_ta_updates(websocket: WebSocket, symbol: str = Query(...), timeframe: str = Query("1m")):
    """
    WebSocket feed streaming real-time indicator updates for a specific symbol/timeframe.
    """
    await websocket.accept()
    
    pool = get_redis_pool()
    redis_conn = Redis(connection_pool=pool)
    pubsub = redis_conn.pubsub()
    
    channel_name = f"ta:indicators:{symbol.upper()}:{timeframe}"
    await pubsub.subscribe(channel_name)
    logger.info(f"WebSocket client subscribed to {channel_name}")
    
    # Send the latest cached dataset on connection initialize
    latest = ta_pipeline_instance.get_latest_indicators(symbol, timeframe)
    if latest:
        await websocket.send_json(latest)
        
    keep_alive_task = None
    
    async def keep_alive():
        try:
            while True:
                await asyncio.sleep(15)
                await websocket.send_json({"ping": True})
        except asyncio.CancelledError:
            pass
        except Exception:
            pass
            
    keep_alive_task = asyncio.create_task(keep_alive())
    
    try:
        while True:
            # Read messages from Redis PubSub channel
            msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if msg:
                data_str = msg.get("data")
                if data_str:
                    payload = json.loads(data_str)
                    await websocket.send_json(payload)
            await asyncio.sleep(0.05)
    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected from {channel_name}")
    except Exception as e:
        logger.error(f"Error on WebSocket stream: {e}")
    finally:
        if keep_alive_task:
            keep_alive_task.cancel()
        await pubsub.unsubscribe(channel_name)
        await redis_conn.aclose()

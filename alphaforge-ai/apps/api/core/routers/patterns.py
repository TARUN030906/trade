from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List, Dict, Any, Optional
from core.services.patterns.engine import pattern_engine
from core.services.patterns.historical_tracker import historical_tracker
import asyncio
import json
import logging
from redis_client import get_redis_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/patterns", tags=["Pattern Recognition"])

@router.get("/latest")
def get_latest_patterns(
    symbol: str = Query(..., description="Target symbol"),
    timeframe: str = Query("1m", description="Candle timeframe")
):
    """
    Fetch the latest active patterns found in current buffer cache.
    """
    return pattern_engine.get_latest_patterns(symbol, timeframe)

@router.get("/stats")
def get_pattern_stats():
    """
    Get aggregated win rate and occurrences matrix from historical analyzer.
    """
    return historical_tracker.get_statistics()

@router.websocket("/stream")
async def patterns_websocket_stream(websocket: WebSocket, symbol: str = "BTCUSDT"):
    """
    WebSocket stream broadcasting pattern updates for a symbol.
    """
    await websocket.accept()
    redis = get_redis_client()
    pub = redis.pubsub()
    channel = f"patterns:events:{symbol.upper()}"
    
    try:
        pub.subscribe(channel)
        logger.info(f"WebSocket client connected to patterns stream: {symbol}")
        
        while True:
            # Check for messages from client (optional, to keep socket open)
            try:
                # Non-blocking receive check
                await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
            except asyncio.TimeoutError:
                pass
            
            # Read from Redis channel subscription
            msg = pub.get_message(ignore_subscribe_messages=True, timeout=0.5)
            if msg and msg.get("data"):
                data_str = msg["data"].decode("utf-8")
                await websocket.send_text(data_str)
                
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected from patterns stream: {symbol}")
    except Exception as e:
        logger.error(f"Error in patterns websocket stream: {e}")
    finally:
        try:
            pub.unsubscribe(channel)
            await websocket.close()
        except:
            pass

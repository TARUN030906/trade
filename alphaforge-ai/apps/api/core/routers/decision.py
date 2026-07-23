from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List, Dict, Any, Optional
from core.services.decision_support.publisher import decision_pipeline
from core.services.decision_support.historical import historical_evaluation_engine
import asyncio
import json
import logging
from redis_client import get_redis_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/decision", tags=["Decision Intelligence"])

@router.get("/latest")
def get_latest_decision(
    symbol: str = Query(..., description="Target symbol"),
    timeframe: str = Query("1m", description="Candle timeframe")
):
    """
    Fetch the latest synthesized decision support intelligence report.
    """
    report = decision_pipeline.get_latest_decision(symbol, timeframe)
    return report

@router.get("/history")
def get_decision_history(
    symbol: Optional[str] = Query(None, description="Optional symbol filter"),
    limit: int = Query(50, description="Records limit")
):
    """
    Retrieve chronological list of logged evidence decisions.
    """
    return historical_evaluation_engine.get_history(symbol, limit)

@router.get("/evaluation")
def get_historical_evaluation():
    """
    Query rolling metrics (consistency index, average confidence score, outcomes accuracy).
    """
    return historical_evaluation_engine.get_evaluation_stats().dict()

@router.websocket("/stream")
async def decision_websocket_stream(websocket: WebSocket, symbol: str = "BTCUSDT"):
    """
    WebSocket stream broadcasting real-time decision updates for a symbol.
    """
    await websocket.accept()
    redis = get_redis_client()
    pub = redis.pubsub()
    channel = f"decision:events:{symbol.upper()}"
    
    try:
        pub.subscribe(channel)
        logger.info(f"WebSocket client connected to Decision stream: {symbol}")
        
        while True:
            try:
                # Keepalive check
                await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
            except asyncio.TimeoutError:
                pass
            
            msg = pub.get_message(ignore_subscribe_messages=True, timeout=0.5)
            if msg and msg.get("data"):
                data_str = msg["data"].decode("utf-8")
                await websocket.send_text(data_str)
                
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected from Decision stream: {symbol}")
    except Exception as e:
        logger.error(f"Error in decision WebSocket stream: {e}")
    finally:
        try:
            pub.unsubscribe(channel)
            await websocket.close()
        except:
            pass

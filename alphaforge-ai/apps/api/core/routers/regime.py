from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, HTTPException
from typing import List, Dict, Any, Optional
from core.services.regime.timeline import regime_timeline_manager
from core.services.regime.models import RegimeSnapshot
import asyncio
import json
import logging
from redis_client import get_redis_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/regime", tags=["Market Regime Detection & Multi-Timeframe"])

@router.get("/snapshot", response_model=RegimeSnapshot)
def get_current_snapshot(
    instrument: str = Query(..., description="Stock ticker symbol (e.g. INFY)"),
    timeframe: str = Query(..., description="Timeframe interval (e.g. 1D)")
):
    """
    Get latest regime snapshot for designated instrument and timeframe.
    """
    snap = regime_timeline_manager.get_latest_snapshot(instrument, timeframe)
    if not snap:
        raise HTTPException(status_code=404, detail="Regime snapshot not found.")
    return snap

@router.get("/transitions")
def get_regime_transitions(
    instrument: str = Query(..., description="Stock ticker symbol (e.g. INFY)"),
    timeframe: str = Query(..., description="Timeframe interval (e.g. 1D)"),
    limit: int = Query(50, description="Transitions log count limit")
):
    """
    Get list of transitions for designated instrument and timeframe.
    """
    return regime_timeline_manager.get_transitions(instrument, timeframe, limit)

@router.get("/history", response_model=List[RegimeSnapshot])
def get_historical_regimes(
    instrument: str = Query(..., description="Stock ticker symbol (e.g. INFY)"),
    timeframe: str = Query(..., description="Timeframe interval (e.g. 1D)"),
    limit: int = Query(50, description="Chronological timeline count limit")
):
    """
    Get historical timeline logs of regime snapshots.
    """
    return regime_timeline_manager.get_historical_timeline(instrument, timeframe, limit)

@router.websocket("/stream")
async def regime_websocket_stream(websocket: WebSocket):
    """
    WebSocket channel broadcasting real-time regime snapshot updates.
    """
    await websocket.accept()
    redis = get_redis_client()
    pub = redis.pubsub()
    channel = "regime:channel:broadcast"
    
    try:
        pub.subscribe(channel)
        logger.info("WebSocket client connected to Market Regime stream.")
        
        while True:
            try:
                # Receive client keepalive text
                await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
            except asyncio.TimeoutError:
                pass
            
            msg = pub.get_message(ignore_subscribe_messages=True, timeout=0.5)
            if msg and msg.get("data"):
                data_str = msg["data"].decode("utf-8")
                await websocket.send_text(data_str)
                
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected from Market Regime stream.")
    except Exception as e:
        logger.error(f"Error in regime WebSocket stream: {e}")
    finally:
        try:
            pub.unsubscribe(channel)
            await websocket.close()
        except:
            pass

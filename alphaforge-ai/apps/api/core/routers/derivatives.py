import asyncio
import json
import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, HTTPException
from datetime import datetime, timezone

from core.services.derivatives.models import DerivativesSnapshot
from core.services.derivatives.service import options_analytics_service
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/derivatives", tags=["Options & Derivatives Analytics"])

@router.get("/snapshot", response_model=DerivativesSnapshot)
async def get_derivatives_snapshot(
    instrument: str = Query("NIFTY", description="Underlying token symbol"),
    expiry: str = Query(None, description="Expiry date in format YYYY-MM-DD")
):
    """
    Returns the latest Options Analytics, Greeks, Open Interest and Max Pain snapshot.
    """
    if not expiry:
        # Default to standard future date
        expiry = "2026-07-30"
        
    snapshot = options_analytics_service.retrieve_latest_snapshot(instrument, expiry)
    
    if not snapshot:
        # Auto-provision mock dataset if not present in timeline database
        # This keeps the system fully functional out-of-the-box
        spot_prices = {"NIFTY": 18500.0, "RELIANCE": 2450.0, "INFY": 1500.0, "AAPL": 175.0, "MSFT": 320.0}
        spot = spot_prices.get(instrument.upper(), 100.0)
        snapshot = options_analytics_service.generate_mock_snapshot(instrument.upper(), spot, expiry)
        
    return snapshot

@router.get("/history", response_model=List[Dict[str, Any]])
async def get_derivatives_history(
    instrument: str = Query("NIFTY", description="Underlying token symbol"),
    expiry: str = Query("2026-07-30", description="Expiry date in format YYYY-MM-DD"),
    limit: int = Query(50, description="Limit of historical logs")
):
    """
    Gets time series metrics logs for PCR, Max Pain, IV and Flows.
    """
    metrics = options_analytics_service.retrieve_historical_metrics(instrument, expiry, limit)
    return metrics

@router.websocket("/stream/{instrument}/{expiry}")
async def stream_derivatives(websocket: WebSocket, instrument: str, expiry: str):
    """
    Establishes a WebSocket connection broadcasting live derivatives metrics updates.
    """
    await websocket.accept()
    logger.info(f"Derivatives WebSocket stream opened for {instrument} {expiry}")
    
    # Send initial snapshot immediately
    snapshot = options_analytics_service.retrieve_latest_snapshot(instrument, expiry)
    if not snapshot:
        spot_prices = {"NIFTY": 18500.0, "RELIANCE": 2450.0, "INFY": 1500.0}
        spot = spot_prices.get(instrument.upper(), 100.0)
        snapshot = options_analytics_service.generate_mock_snapshot(instrument, spot, expiry)
        
    await websocket.send_text(snapshot.json())
    
    # Subscribe to Redis PubSub channel for real-time broadcasts
    try:
        redis = get_redis_client()
        pubsub = redis.pubsub()
        pubsub.subscribe(f"derivatives:channel:{instrument.upper()}")
        
        while True:
            # Poll PubSub non-blocking
            message = pubsub.get_message(ignore_subscribe_messages=True)
            if message and message.get("type") == "message":
                data_str = message["data"].decode("utf-8")
                # Parse to verify matches requested expiry
                try:
                    parsed = json.loads(data_str)
                    if parsed.get("expiry") == expiry:
                        await websocket.send_text(data_str)
                except Exception:
                    await websocket.send_bytes(message["data"])
                    
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        logger.info(f"Derivatives WebSocket stream disconnected for {instrument} {expiry}")
    except Exception as e:
        logger.error(f"Error in derivatives WebSocket stream: {e}")
        try:
            await websocket.close()
        except Exception:
            pass

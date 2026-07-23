from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query, Body
from typing import List, Dict, Any, Optional
import asyncio
import json
import logging
from redis_client import get_redis_client

from core.services.alerts.models import AlertConfig, AlertOccurrence, AlertStatus, ScreenerTemplate, AlertPriority
from core.services.alerts.manager import AlertManager, AlertRegistry
from core.services.alerts.screener import ScreenerService, WatchlistMonitor
from core.services.alerts.history import AlertHistoryManager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alerts", tags=["Intelligent Alerts, Screeners & Continuous Market Monitoring"])

# Shared singletons (or mocked DB session)
alert_registry = AlertRegistry()
alert_manager = AlertManager(alert_registry)
alert_history = AlertHistoryManager()
watchlist_monitor = WatchlistMonitor()

# Preseed some configs for testing/demonstration
default_config = AlertConfig(
    name="RSI Overbought Alert",
    expression="RSI_14 > 70",
    priority=AlertPriority.HIGH,
    snooze_seconds=60
)
alert_registry.register(default_config)

@router.post("/configs", response_model=AlertConfig)
def create_alert_config(config: AlertConfig = Body(...)):
    """
    Create a new alert logic definition configuration.
    """
    alert_registry.register(config)
    return config

@router.delete("/configs/{config_id}")
def delete_alert_config(config_id: str):
    """
    Delete / remove an alert config.
    """
    if not alert_registry.get(config_id):
        raise HTTPException(status_code=404, detail="Alert config not found.")
    alert_registry.unregister(config_id)
    return {"status": "SUCCESS"}

@router.get("/configs", response_model=List[AlertConfig])
def list_active_configs():
    """
    Lists all active monitoring configurations.
    """
    return alert_registry.list_active()

@router.get("/history", response_model=List[AlertOccurrence])
def get_alert_history(
    config_id: Optional[str] = Query(None),
    instrument: Optional[str] = Query(None)
):
    """
    Retrieve logs execution history for triggered occurrences.
    """
    return alert_history.get_history(config_id=config_id, instrument=instrument)

@router.post("/configs/{config_id}/acknowledge")
def acknowledge_alert(occ_id: str = Query(...)):
    """
    Acknowledge a specific alert instance trigger.
    """
    occ = alert_manager.acknowledge_alert(occ_id)
    if not occ:
        raise HTTPException(status_code=404, detail="Alert occurrence not found.")
    # Archive in history
    alert_history.save_occurrence(occ)
    return {"status": "ACKNOWLEDGED", "occurrence": occ}

@router.post("/configs/{config_id}/snooze")
def snooze_alert(occ_id: str = Query(...), seconds: int = Query(300)):
    """
    Snooze a specific trigger occurrence.
    """
    occ = alert_manager.snooze_alert(occ_id, snooze_seconds=seconds)
    if not occ:
        raise HTTPException(status_code=404, detail="Alert occurrence not found.")
    alert_history.save_occurrence(occ)
    return {"status": "SNOOZED", "occurrence": occ}

@router.post("/screen/built-in")
def run_built_in_screener(
    screener_type: str = Query(..., description="Screen metric type e.g. TOP_GAINERS, BREAKOUTS, HIGH_IV"),
    market_stats: List[Dict[str, Any]] = Body(..., description="List of instrument stats models")
):
    """
    Trigger immediate execution of built-in scanning screens on provided items list.
    """
    return ScreenerService.run_built_in_screener(screener_type, market_stats)

@router.post("/screen/custom")
def run_custom_screener(
    expression: str = Query(..., description="Expression condition, e.g. close > 100 AND rsi_14 < 30"),
    market_stats: List[Dict[str, Any]] = Body(...)
):
    """
    Trigger execution of a custom compiled expression scanner.
    """
    return ScreenerService.run_custom_screener(expression, market_stats)

@router.websocket("/stream")
async def alerts_websocket_stream(websocket: WebSocket):
    """
    WebSocket channel streaming triggered alert notifications in real-time.
    """
    await websocket.accept()
    redis = get_redis_client()
    pub = redis.pubsub()
    channel = "alerts:channel:broadcast"
    
    try:
        pub.subscribe(channel)
        logger.info("WebSocket client connected to Alert stream.")
        
        while True:
            try:
                # Keepalive ping
                await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
            except asyncio.TimeoutError:
                pass
            
            msg = pub.get_message(ignore_subscribe_messages=True, timeout=0.5)
            if msg and msg.get("data"):
                data_str = msg["data"].decode("utf-8")
                await websocket.send_text(data_str)
                
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected from Alert stream.")
    except Exception as e:
        logger.error(f"Error in alerts WebSocket stream: {e}")
    finally:
        try:
            pub.unsubscribe(channel)
            await websocket.close()
        except:
            pass

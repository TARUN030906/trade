from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List, Dict, Any, Optional
from core.services.news.timeline import news_timeline_manager
from core.services.news.clustering import event_clustering_engine
import asyncio
import json
import logging
from redis_client import get_redis_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/news", tags=["Financial News Intelligence"])

@router.get("/feed")
def get_articles_feed(
    limit: int = Query(50, description="Article count limit")
):
    """
    Get raw chronological normalized articles feed.
    """
    events = event_clustering_engine.get_events()
    articles = []
    for evt in events:
        articles.extend(evt.linked_articles)
    # Sort by time desc
    articles.sort(key=lambda a: a.publication_time, reverse=True)
    return articles[:limit]

@router.get("/events")
def get_clustered_events(
    status: Optional[str] = Query(None, description="Filter by EventStatus")
):
    """
    Get clustered MarketEvent objects representing aggregated news stories.
    """
    from core.services.news.models import EventStatus
    evt_status = None
    if status:
        try:
            evt_status = EventStatus(status.upper())
        except ValueError:
             pass
    return event_clustering_engine.get_events(evt_status)

@router.get("/timeline")
def get_news_timeline(
    symbol: Optional[str] = Query(None, description="Filter by token symbol (e.g. RELIANCE)"),
    limit: int = Query(50, description="Timeline records count limit")
):
    """
    Get timeline markers of MarketEvents representing evolving storylines.
    """
    return news_timeline_manager.get_events(limit, symbol)

@router.websocket("/stream")
async def news_websocket_stream(websocket: WebSocket):
    """
    WebSocket channel broadcasting real-time MarketEvents.
    """
    await websocket.accept()
    redis = get_redis_client()
    pub = redis.pubsub()
    channel = "news:channel:broadcast"
    
    try:
        pub.subscribe(channel)
        logger.info("WebSocket client connected to News Intelligence stream.")
        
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
        logger.info("WebSocket client disconnected from News Intelligence stream.")
    except Exception as e:
        logger.error(f"Error in news WebSocket stream: {e}")
    finally:
        try:
            pub.unsubscribe(channel)
            await websocket.close()
        except:
            pass

import sqlite3
import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.services.news.models import MarketEvent, EventStatus
from core.services.news.clustering import event_clustering_engine
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

DB_PATH = "news_intelligence.db"

class NewsTimelineManager:
    """
    Manages live timeline indexing, caching inside Redis, and archival logging
    into SQL historical logs.
    """
    def __init__(self):
        self._init_db()
        
    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT,
                title TEXT,
                summary TEXT,
                status TEXT,
                related_instruments TEXT,
                related_sectors TEXT,
                overall_sentiment REAL,
                confidence REAL,
                json_data TEXT,
                timestamp TEXT
            )
        """)
        conn.commit()
        conn.close()

    def log_event(self, event: MarketEvent):
        # 1. Save to SQLite database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Serialize fields
        instruments_str = ",".join(event.related_instruments)
        sectors_str = ",".join(event.related_sectors)
        
        # We store complete JSON
        json_data = event.json()
        now_str = datetime.utcnow().isoformat()
        
        cursor.execute("""
            INSERT OR REPLACE INTO market_events 
            (event_id, event_type, title, summary, status, related_instruments, related_sectors, overall_sentiment, confidence, json_data, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.event_id,
            event.event_type.value,
            event.title,
            event.summary,
            event.status.value,
            instruments_str,
            sectors_str,
            event.sentiment_evolution[-1]["sentiment"] if event.sentiment_evolution else 0.0,
            event.confidence,
            json_data,
            now_str
        ))
        conn.commit()
        conn.close()
        
        # 2. Cache in Redis
        try:
            redis = get_redis_client()
            # Cache individual event details
            redis.set(f"news:event:{event.event_id}", json_data, ex=86400) # expire in 24 hours
            
            # Append event to list index
            redis.lpush("news:events:latest", event.event_id)
            redis.ltrim("news:events:latest", 0, 99) # keep latest 100
            
            # Broadcaster updates
            redis.publish("news:channel:broadcast", json_data)
        except Exception as e:
            logger.error(f"Redis cache updates failed for news: {e}")

    def get_events(self, limit: int = 50, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        if symbol:
            cursor.execute("""
                SELECT json_data FROM market_events 
                WHERE related_instruments LIKE ? 
                ORDER BY timestamp DESC LIMIT ?
            """, (f"%{symbol}%", limit))
        else:
            cursor.execute("""
                SELECT json_data FROM market_events 
                ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            
        rows = cursor.fetchall()
        conn.close()
        
        events = []
        for r in rows:
            events.append(json.loads(r[0]))
        return events

# Global timeline manager
news_timeline_manager = NewsTimelineManager()

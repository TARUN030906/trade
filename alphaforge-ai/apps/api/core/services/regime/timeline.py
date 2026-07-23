import sqlite3
import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from core.services.regime.models import RegimeSnapshot, MarketRegimeType, TransitionState
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

DB_PATH = "news_intelligence.db"  # Keep in shared SQLite database for easy access unified context

class RegimeTimelineManager:
    """
    Manages persistence of regime snapshots and transitions to SQLite and Redis cache.
    """
    def __init__(self):
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_regime_snapshots (
                instrument TEXT,
                timeframe TEXT,
                current_regime TEXT,
                confidence REAL,
                transition_state TEXT,
                json_data TEXT,
                timestamp TEXT,
                PRIMARY KEY (instrument, timeframe)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_regime_transitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument TEXT,
                timeframe TEXT,
                prev_regime TEXT,
                new_regime TEXT,
                transition_state TEXT,
                timestamp TEXT
            )
        """)
        conn.commit()
        conn.close()

    def get_latest_snapshot(self, instrument: str, timeframe: str) -> Optional[RegimeSnapshot]:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT json_data FROM market_regime_snapshots 
            WHERE instrument = ? AND timeframe = ?
        """, (instrument, timeframe))
        row = cursor.fetchone()
        conn.close()
        if row:
            return RegimeSnapshot.parse_raw(row[0])
        return None

    def save_snapshot(self, snapshot: RegimeSnapshot, prev_regime: Optional[MarketRegimeType] = None):
        # 1. Save to SQLite database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        json_data = snapshot.json()
        now_str = datetime.utcnow().isoformat()
        
        cursor.execute("""
            INSERT OR REPLACE INTO market_regime_snapshots 
            (instrument, timeframe, current_regime, confidence, transition_state, json_data, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot.instrument,
            snapshot.timeframe,
            snapshot.current_regime.value,
            snapshot.confidence,
            snapshot.transition_state.value,
            json_data,
            now_str
        ))
        
        # Log transition if changed
        if prev_regime and prev_regime != snapshot.current_regime:
            cursor.execute("""
                INSERT INTO market_regime_transitions 
                (instrument, timeframe, prev_regime, new_regime, transition_state, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                snapshot.instrument,
                snapshot.timeframe,
                prev_regime.value,
                snapshot.current_regime.value,
                snapshot.transition_state.value,
                now_str
            ))
            
        conn.commit()
        conn.close()

        # 2. Cache inside Redis and publish
        try:
            redis = get_redis_client()
            key_name = f"regime:snap:{snapshot.instrument}:{snapshot.timeframe}"
            redis.set(key_name, json_data, ex=86400)  # expires in 24 hours
            
            # Pub/Sub publish
            redis.publish("regime:channel:broadcast", json_data)
            
            # Record latest list
            redis.lpush(f"regime:history:{snapshot.instrument}:{snapshot.timeframe}", json_data)
            redis.ltrim(f"regime:history:{snapshot.instrument}:{snapshot.timeframe}", 0, 99)
        except Exception as e:
            logger.error(f"Redis regime logging failed: {e}")

    def get_transitions(self, instrument: str, timeframe: str, limit: int = 50) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT prev_regime, new_regime, transition_state, timestamp FROM market_regime_transitions
            WHERE instrument = ? AND timeframe = ?
            ORDER BY id DESC LIMIT ?
        """, (instrument, timeframe, limit))
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "prev_regime": r[0],
                "new_regime": r[1],
                "transition_state": r[2],
                "timestamp": r[3]
            }
            for r in rows
        ]

    def get_historical_timeline(self, instrument: str, timeframe: str, limit: int = 50) -> List[RegimeSnapshot]:
        # Try checking Redis history list first
        try:
            redis = get_redis_client()
            cached_items = redis.lrange(f"regime:history:{instrument}:{timeframe}", 0, limit - 1)
            if cached_items:
                return [RegimeSnapshot.parse_raw(item.decode("utf-8")) for item in cached_items]
        except Exception:
            pass

        # SQLite fallback
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT json_data FROM market_regime_snapshots
            WHERE instrument = ? AND timeframe = ?
            ORDER BY timestamp DESC LIMIT ?
        """, (instrument, timeframe, limit))
        rows = cursor.fetchall()
        conn.close()
        return [RegimeSnapshot.parse_raw(r[0]) for r in rows]

# Global instance
regime_timeline_manager = RegimeTimelineManager()

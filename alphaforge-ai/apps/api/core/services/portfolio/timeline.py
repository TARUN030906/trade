import json
import sqlite3
import redis
from datetime import datetime
from typing import List, Optional
from .models import PortfolioSnapshot

class PortfolioTimelineManager:
    """Combines SQLite for historical serialization audits with Redis for hot cache / update PubSub broadcasting."""
    
    def __init__(self, db_path: str = "portfolio_intelligence.db", redis_host: str = "localhost", redis_port: int = 6379):
        self.db_path = db_path
        self.redis_client = None
        
        # Connect to Redis
        try:
            self.redis_client = redis.StrictRedis(
                host=redis_host, port=redis_port, decode_responses=True,
                socket_timeout=1.0, socket_connect_timeout=1.0
            )
            self.redis_client.ping()
        except Exception:
            self.redis_client = None
            
        # Initialize SQLite Db
        self._init_sqlite()
        
    def _init_sqlite(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS portfolio_snapshots (
                portfolio_id TEXT,
                timestamp TEXT,
                snapshot_data TEXT,
                PRIMARY KEY (portfolio_id, timestamp)
            )
        """)
        conn.commit()
        conn.close()
        
    def save_snapshot(self, snapshot: PortfolioSnapshot):
        # 1. SQLite insert
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO portfolio_snapshots (portfolio_id, timestamp, snapshot_data) VALUES (?, ?, ?)",
            (snapshot.portfolio_id, snapshot.timestamp.isoformat(), snapshot.model_dump_json())
        )
        conn.commit()
        conn.close()
        
        # 2. Redis Cache
        if self.redis_client:
            try:
                cache_key = f"cache:portfolio:{snapshot.portfolio_id}"
                channel_name = f"channel:portfolio:{snapshot.portfolio_id}"
                raw_json = snapshot.model_dump_json()
                
                # Cache latest
                self.redis_client.set(cache_key, raw_json)
                # Broadcast real-time stream updates
                self.redis_client.publish(channel_name, raw_json)
            except Exception:
                # Fail gracefully if Redis drops
                pass
                
    def get_latest_snapshot(self, portfolio_id: str) -> Optional[PortfolioSnapshot]:
        # 1. Check Redis Cache
        if self.redis_client:
            try:
                cache_key = f"cache:portfolio:{portfolio_id}"
                data = self.redis_client.get(cache_key)
                if data:
                    return PortfolioSnapshot.model_validate(json.loads(data))
            except Exception:
                pass
                
        # 2. Read from SQLite
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT snapshot_data FROM portfolio_snapshots WHERE portfolio_id = ? ORDER BY timestamp DESC LIMIT 1",
            (portfolio_id,)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return PortfolioSnapshot.model_validate(json.loads(row[0]))
            
        return None
        
    def get_snapshots_history(self, portfolio_id: str, limit: int = 100) -> List[PortfolioSnapshot]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT snapshot_data FROM portfolio_snapshots WHERE portfolio_id = ? ORDER BY timestamp DESC LIMIT ?",
            (portfolio_id, limit)
        )
        rows = cursor.fetchall()
        conn.close()
        
        snapshots: List[PortfolioSnapshot] = []
        for row in rows:
            try:
                snapshots.append(PortfolioSnapshot.model_validate(json.loads(row[0])))
            except Exception:
                continue
                
        # Reverse to return chronologically ordered list
        snapshots.reverse()
        return snapshots

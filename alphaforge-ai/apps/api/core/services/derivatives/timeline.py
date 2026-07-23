import sqlite3
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from core.services.derivatives.models import DerivativesSnapshot
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

DB_PATH = "derivatives_intelligence.db"

class DerivativesTimelineManager:
    """
    Manages SQLite-based persistence and Redis-based real-time caching
    for Option Chains, Greeks, and Derivatives analytics snapshots.
    """
    def __init__(self):
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Table storing complete serialized snapshots for rapid retrieval
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS derivatives_snapshots (
                instrument TEXT,
                expiry TEXT,
                spot_price REAL,
                pcr REAL,
                max_pain REAL,
                json_data TEXT,
                timestamp TEXT,
                PRIMARY KEY (instrument, expiry)
            )
        """)
        
        # Historical metrics table to support graphing of PCR, Max Pain, IV over time
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS derivatives_historical_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument TEXT,
                expiry TEXT,
                spot_price REAL,
                pcr REAL,
                max_pain REAL,
                weighted_iv REAL,
                large_flow REAL,
                timestamp TEXT
            )
        """)
        
        conn.commit()
        conn.close()

    def save_snapshot(self, snapshot: DerivativesSnapshot):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        json_data = snapshot.json()
        now_str = datetime.now(timezone.utc).isoformat()
        
        # Save current snapshot
        cursor.execute("""
            INSERT OR REPLACE INTO derivatives_snapshots 
            (instrument, expiry, spot_price, pcr, max_pain, json_data, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot.instrument,
            snapshot.expiry,
            snapshot.spot_price,
            snapshot.pcr_ratio,
            snapshot.max_pain_strike,
            json_data,
            now_str
        ))
        
        # Calculate a weighted average IV across all options in chain as a simple metric
        total_iv_weights = 0.0
        total_weight = 0.0
        for item in snapshot.option_chain:
            for opt in [item.call, item.put]:
                if opt and opt.implied_volatility > 0:
                    weight = opt.open_interest or 100
                    total_iv_weights += opt.implied_volatility * weight
                    total_weight += weight
                    
        avg_iv = (total_iv_weights / total_weight) if total_weight > 0 else 0.0
        
        # Insert historical log item
        cursor.execute("""
            INSERT INTO derivatives_historical_logs 
            (instrument, expiry, spot_price, pcr, max_pain, weighted_iv, large_flow, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot.instrument,
            snapshot.expiry,
            snapshot.spot_price,
            snapshot.pcr_ratio,
            snapshot.max_pain_strike,
            avg_iv,
            float(snapshot.flow_summary.large_trade_volume),
            snapshot.timestamp
        ))
        
        conn.commit()
        conn.close()
        
        # Cache snapshot in Redis & publish to pub/sub channel
        try:
            redis = get_redis_client()
            key_name = f"derivatives:snap:{snapshot.instrument}:{snapshot.expiry}"
            redis.set(key_name, json_data, ex=86400) # 24 hrs expiry
            
            # Pub/sub channel for live WS consumers
            redis.publish(f"derivatives:channel:{snapshot.instrument}", json_data)
            
            # Save raw snapshot to history list
            redis.lpush(f"derivatives:history:{snapshot.instrument}:{snapshot.expiry}", json_data)
            redis.ltrim(f"derivatives:history:{snapshot.instrument}:{snapshot.expiry}", 0, 99)
        except Exception as e:
            logger.error(f"Redis derivatives persistence failed: {e}")

    def get_latest_snapshot(self, instrument: str, expiry: str) -> Optional[DerivativesSnapshot]:
        # Try Redis first
        try:
            redis = get_redis_client()
            key_name = f"derivatives:snap:{instrument}:{expiry}"
            cached = redis.get(key_name)
            if cached:
                return DerivativesSnapshot.parse_raw(cached.decode("utf-8"))
        except Exception:
            pass
            
        # SQLite Fallback
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT json_data FROM derivatives_snapshots 
            WHERE instrument = ? AND expiry = ?
        """, (instrument, expiry))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return DerivativesSnapshot.parse_raw(row[0])
        return None

    def get_historical_metrics(self, instrument: str, expiry: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Returns time series of key metrics for UI graphs."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT spot_price, pcr, max_pain, weighted_iv, large_flow, timestamp 
            FROM derivatives_historical_logs
            WHERE instrument = ? AND expiry = ?
            ORDER BY id ASC LIMIT ?
        """, (instrument, expiry, limit))
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                "spot_price": r[0],
                "pcr": r[1],
                "max_pain": r[2],
                "weighted_iv": r[3],
                "large_flow": r[4],
                "timestamp": r[5]
            }
            for r in rows
        ]

# Global instance
derivatives_timeline_manager = DerivativesTimelineManager()

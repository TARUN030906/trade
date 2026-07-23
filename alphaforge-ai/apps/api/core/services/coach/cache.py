import json
import logging
from typing import Dict, Any, Optional
from redis.asyncio import Redis
from redis_client import get_redis_pool

logger = logging.getLogger(__name__)

class BehaviorCache:
    @staticmethod
    async def cache_snapshot(user_id: Any, snapshot: Any) -> None:
        """
        Store a behavior snapshot serialized JSON representation in Redis.
        """
        pool = get_redis_pool()
        redis_conn = Redis(connection_pool=pool)
        try:
            key = f"coach:snapshot:{user_id}"
            data = {
                "id": str(snapshot.id),
                "user_id": str(snapshot.user_id),
                "analysis_period": snapshot.analysis_period,
                "trading_discipline_score": snapshot.trading_discipline_score,
                "risk_management_score": snapshot.risk_management_score,
                "entry_quality_score": snapshot.entry_quality_score,
                "exit_quality_score": snapshot.exit_quality_score,
                "position_sizing_score": snapshot.position_sizing_score,
                "emotional_stability_score": snapshot.emotional_stability_score,
                "behavioral_patterns_detected": snapshot.behavioral_patterns_detected,
                "top_strengths": snapshot.top_strengths,
                "improvement_opportunities": snapshot.improvement_opportunities,
                "recommended_learning_topics": snapshot.recommended_learning_topics,
                "coaching_summary": snapshot.coaching_summary,
                "progress_trend": snapshot.progress_trend,
                "timestamp": snapshot.timestamp.isoformat()
            }
            # Cache for 1 hour (3600 seconds)
            await redis_conn.setex(key, 3600, json.dumps(data))
            
            # Trigger real-time coaching alert stream to dashboard websocket
            ws_channel = f"dashboard:updated:{user_id}"
            await redis_conn.publish(ws_channel, json.dumps({
                "event": "COACH_SNAPSHOT_UPDATED",
                "data": data
            }))
            logger.info(f"Successfully cached and streamed snapshot for user {user_id}")
        except Exception as e:
            logger.error(f"Error caching behavior snapshot: {e}")
        finally:
            await redis_conn.aclose()

    @staticmethod
    async def get_cached_snapshot(user_id: Any) -> Optional[Dict[str, Any]]:
        """
        Retrieve a cached behavior snapshot from Redis if present.
        """
        pool = get_redis_pool()
        redis_conn = Redis(connection_pool=pool)
        try:
            key = f"coach:snapshot:{user_id}"
            data_str = await redis_conn.get(key)
            if data_str:
                return json.loads(data_str)
            return None
        except Exception as e:
            logger.error(f"Error reading cached snapshot: {e}")
            return None
        finally:
            await redis_conn.aclose()
            
    @staticmethod
    async def clear_cache(user_id: Any) -> None:
        """
        Invalidate cached values.
        """
        pool = get_redis_pool()
        redis_conn = Redis(connection_pool=pool)
        try:
            key = f"coach:snapshot:{user_id}"
            await redis_conn.delete(key)
        except Exception as e:
            logger.error(f"Error deleting cached snapshot: {e}")
        finally:
            await redis_conn.aclose()
Class_Name = "BehaviorCache"

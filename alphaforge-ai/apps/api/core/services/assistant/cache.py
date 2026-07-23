import json
import logging
from typing import Optional, Any
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

class KnowledgeCache:
    """
    Knowledge Cache layer using Redis.
    Falls back to a memory dict if connection or execution fails.
    """

    def __init__(self):
        self._local_cache = {}

    def get(self, key: str) -> Optional[Any]:
        """
        Retrieves a serialized state from cache by key.
        """
        # Try Redis
        try:
            redis = get_redis_client()
            val = redis.get(key)
            if val:
                return json.loads(val)
        except Exception as e:
            logger.warning(f"Redis cache fetch failed for '{key}', checking memory fallback: {e}")
            
        # Memory Fallback
        return self._local_cache.get(key)

    def set(self, key: str, value: Any, expire_seconds: int = 3600):
        """
        Compresses and saves state into Redis.
        """
        try:
            redis = get_redis_client()
            serialized = json.dumps(value)
            redis.set(key, serialized, ex=expire_seconds)
        except Exception as e:
            logger.warning(f"Redis cache set failed for '{key}', saving in memory: {e}")
            self._local_cache[key] = value

    def invalidate(self, key: str):
        """
        Clears key from Redis and memory fallback.
        """
        try:
            redis = get_redis_client()
            redis.delete(key)
        except Exception:
            pass
        self._local_cache.pop(key, None)

# Instantiate global cache
knowledge_cache = KnowledgeCache()

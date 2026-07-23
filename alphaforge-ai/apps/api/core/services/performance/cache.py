import time
import asyncio
from typing import Any, Dict, Optional

class CacheOptimizationEngine:
    """
    Coordinates Multi-Level Cache (L1 Memory, L2 Redis) operations, warming loops,
    and invalidation strategies to minimize fetch latency.
    """
    def __init__(self, redis_client: Optional[Any] = None):
        self.redis = redis_client
        self.l1_cache: Dict[str, Dict[str, Any]] = {}  # {key: {"value": val, "expires_at": ts}}
        self.hits = 0
        self.misses = 0

    def _is_expired(self, item: Dict[str, Any]) -> bool:
        return time.time() > item["expires_at"]

    async def get(self, key: str) -> Optional[Any]:
        """Looks up item in L1 local memory, fallback to L2 Redis."""
        # 1. Check L1 cache
        if key in self.l1_cache:
            item = self.l1_cache[key]
            if not self._is_expired(item):
                self.hits += 1
                return item["value"]
            else:
                del self.l1_cache[key]

        # 2. Check L2 Redis
        if self.redis is not None:
            try:
                # Emulate or execute redis await get
                val = await self.redis.get(key)
                if val:
                    self.hits += 1
                    # Hydrate L1 cache
                    self.l1_cache[key] = {
                        "value": val,
                        "expires_at": time.time() + 60.0  # default 60s L1 TTL
                    }
                    return val
            except Exception:
                pass

        self.misses += 1
        return None

    async def set(self, key: str, value: Any, ttl: float = 300.0):
        """Saves item to L1 in-memory cache and L2 Redis."""
        expires_at = time.time() + ttl
        self.l1_cache[key] = {
            "value": value,
            "expires_at": expires_at
        }
        
        if self.redis is not None:
            try:
                await self.redis.set(key, value, ex=int(ttl))
            except Exception:
                pass

    async def invalidate(self, key: str):
        """Invalidates key across L1 and L2 levels."""
        self.l1_cache.pop(key, None)
        if self.redis is not None:
            try:
                await self.redis.delete(key)
            except Exception:
                pass

    async def warm_cache(self, mapping: Dict[str, Any], ttl: float = 600.0):
        """Warms caching tiers by mass loading keys of high request rates."""
        for key, val in mapping.items():
            await self.set(key, val, ttl)

    def get_stats(self) -> Dict[str, Any]:
        """Computes current hit ratio and count profiles."""
        total = self.hits + self.misses
        hit_ratio = (self.hits / total) if total > 0 else 1.0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_ratio": hit_ratio,
            "l1_keys_count": len(self.l1_cache)
        }

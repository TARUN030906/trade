import json
import logging
from typing import Optional, Any
import redis.asyncio as aioredis
from config import settings

logger = logging.getLogger("alphaforge-cache")

class RedisCacheManager:
    """Manages raw Redis client connections and pooling."""
    
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self._redis: aioredis.Redis | None = None

    def get_client(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
                max_connections=50
            )
            logger.info("Connected to Redis cache pool")
        return self._redis

cache_manager = RedisCacheManager(settings.REDIS_URL)

class BaseCache:
    def __init__(self, prefix: str):
        self.client = cache_manager.get_client()
        self.prefix = prefix

    def _qualify_key(self, key: str) -> str:
        return f"{self.prefix}:{key}"

    async def get(self, key: str) -> Optional[str]:
        return await self.client.get(self._qualify_key(key))

    async def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        await self.client.set(self._qualify_key(key), value, ex=ttl)

    async def delete(self, key: str) -> None:
        await self.client.delete(self._qualify_key(key))

class SessionCache(BaseCache):
    def __init__(self):
        super().__init__("session")

    async def store_session(self, token: str, user_data: dict, ttl_seconds: int) -> None:
        await self.set(token, json.dumps(user_data), ttl=ttl_seconds)

    async def get_session(self, token: str) -> Optional[dict]:
        data = await self.get(token)
        return json.loads(data) if data else None

    async def delete_session(self, token: str) -> None:
        await self.delete(token)

class RateLimitCache(BaseCache):
    def __init__(self):
        super().__init__("ratelimit")

    async def check_limit(self, identifier: str, limit: int, window_seconds: int) -> bool:
        # Simple window rate limiting
        key = self._qualify_key(identifier)
        tokens = await self.client.incr(key)
        if tokens == 1:
            await self.client.expire(key, window_seconds)
        return tokens <= limit

class MarketCache(BaseCache):
    def __init__(self):
        super().__init__("market")

    async def set_tick(self, symbol: str, tick_data: dict) -> None:
        await self.set(f"tick:{symbol}", json.dumps(tick_data), ttl=60)

    async def get_tick(self, symbol: str) -> Optional[dict]:
        data = await self.get(f"tick:{symbol}")
        return json.loads(data) if data else None

class AICache(BaseCache):
    def __init__(self):
        super().__init__("ai")

    async def cache_response(self, prompt_hash: str, response: str, ttl_seconds: int = 1800) -> None:
        await self.set(f"response:{prompt_hash}", response, ttl=ttl_seconds)

    async def get_response(self, prompt_hash: str) -> Optional[str]:
        return await self.get(f"response:{prompt_hash}")

class FeatureFlagCache(BaseCache):
    def __init__(self):
        super().__init__("featureflag")

    async def set_flag(self, flag_key: str, is_enabled: bool) -> None:
        await self.set(flag_key, "1" if is_enabled else "0")

    async def get_flag(self, flag_key: str) -> Optional[bool]:
        val = await self.get(flag_key)
        if val is None:
            return None
        return val == "1"

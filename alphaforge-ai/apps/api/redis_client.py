import redis.asyncio as aioredis
from config import settings

_redis_pool = None

def get_redis_pool():
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.ConnectionPool.from_url(settings.REDIS_URL)
    return _redis_pool

async def get_redis_client():
    """
    Dependency injection helper providing Redis client connections.
    """
    pool = get_redis_pool()
    client = aioredis.Redis(connection_pool=pool)
    try:
        yield client
    finally:
        await client.aclose()


# Reusable shared modules connection instance
redis_client = aioredis.Redis(connection_pool=get_redis_pool())

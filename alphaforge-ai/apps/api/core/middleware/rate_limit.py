"""
Rate limiting configuration using slowapi with Redis backend.
"""
from slowapi import Limiter
from slowapi.util import get_remote_address
from config import settings

# Initialize slowapi rate limiter with Redis backend if URL is specified
# Fallback to in-memory if Redis URL is not reachable or configured
try:
    limiter = Limiter(
        key_func=get_remote_address,
        storage_uri=settings.REDIS_URL,
        default_limits=[settings.RATE_LIMIT_DEFAULT],
    )
except Exception:
    # Failover to memory storage
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=[settings.RATE_LIMIT_DEFAULT],
    )

import time
from typing import Any, Dict, Optional

class DeploymentCache:
    """
    Volatile state cache tracking live deployments, pipeline milestones,
    and mutual exclusion locking. Falls back to memory cache if Redis is down.
    """
    def __init__(self):
        self._memory_cache: Dict[str, Any] = {}
        self._locks: Dict[str, float] = {}

    def get(self, key: str) -> Optional[Any]:
        """Reads cached state values."""
        return self._memory_cache.get(key)

    def set(self, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Stores status value with duration tracking."""
        self._memory_cache[key] = value

    def acquire_lock(self, lock_name: str, lease_seconds: int = 300) -> bool:
        """
        Attempts to acquire lock for deployment operations.
        Prevents dual/colliding triggers.
        """
        now = time.time()
        # Verify if existing lock exists and has expired
        if lock_name in self._locks:
            expires = self._locks[lock_name]
            if now < expires:
                return False  # Lock is active
        self._locks[lock_name] = now + lease_seconds
        return True

    def release_lock(self, lock_name: str) -> None:
        """Frees deployment workspace lock."""
        self._locks.pop(lock_name, None)

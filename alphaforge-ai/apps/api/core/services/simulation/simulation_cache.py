from typing import Dict, Any, Optional

class SimulationCache:
    """Caching service for quick retrieval of simulation outputs."""

    _cache: Dict[str, Any] = {}

    @classmethod
    def get(cls, key: str) -> Optional[Any]:
        return cls._cache.get(key)

    @classmethod
    def set(cls, key: str, value: Any) -> None:
        cls._cache[key] = value

    @classmethod
    def clear(cls) -> None:
        cls._cache.clear()

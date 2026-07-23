import time
from typing import Dict, List, Optional
from .models import AlertOccurrence

class AlertHistoryManager:
    def __init__(self):
        # In-memory history persistence list fallback
        self._history: List[AlertOccurrence] = []

    def save_occurrence(self, occurrence: AlertOccurrence) -> None:
        """
        Saves occurrence log details to standard persistence registry.
        """
        # Avoid saving duplicates
        if any(h.id == occurrence.id for h in self._history):
            return
        self._history.append(occurrence)

    def get_history(
        self,
        config_id: Optional[str] = None,
        instrument: Optional[str] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None
    ) -> List[AlertOccurrence]:
        """
        Filters and fetches occurrence history logs.
        """
        results = self._history
        if config_id:
            results = [r for r in results if r.alert_config_id == config_id]
        if instrument:
            results = [r for r in results if instrument in r.evaluation_result.instruments]
        if start_time:
            results = [r for r in results if r.triggered_at >= start_time]
        if end_time:
            results = [r for r in results if r.triggered_at <= end_time]
        return sorted(results, key=lambda x: x.triggered_at, reverse=True)


class AlertCache:
    def __init__(self):
        # Caches active alerts occurrences
        self._cache: Dict[str, AlertOccurrence] = {}

    def cache_occurrence(self, occurrence: AlertOccurrence) -> None:
        self._cache[occurrence.id] = occurrence

    def get_cached_occurrence(self, occ_id: str) -> Optional[AlertOccurrence]:
        return self._cache.get(occ_id)

    def clear(self) -> None:
        self._cache.clear()

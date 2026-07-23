import time
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class HealthMonitor:
    """
    Tracks and reports real-time metrics of the market data engine.
    Measures latency, counts processed ticks, tracks dropped messages, and computes throughput.
    """
    def __init__(self):
        self._ticks_received = 0
        self._ticks_normalized = 0
        self._ticks_validated = 0
        self._ticks_dropped = 0
        self._total_latency_ms = 0.0
        self._latency_count = 0
        self._start_time = time.time()

    def record_tick_receive(self):
        self._ticks_received += 1

    def record_tick_normalized(self):
        self._ticks_normalized += 1

    def record_tick_validated(self):
        self._ticks_validated += 1

    def record_tick_dropped(self):
        self._ticks_dropped += 1

    def record_latency(self, tick_time_str: str):
        """
        Record the processing latency of a tick from its birth stamp.
        """
        try:
            # Parse ISO datetime
            from datetime import datetime, timezone
            dt = datetime.fromisoformat(tick_time_str.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            delta_ms = (now - dt).total_seconds() * 1000.0
            
            self._total_latency_ms += max(0.0, delta_ms)
            self._latency_count += 1
        except Exception:
            pass

    def get_health_report(self) -> Dict[str, Any]:
        uptime_seconds = max(1.0, time.time() - self._start_time)
        avg_latency = (self._total_latency_ms / self._latency_count) if self._latency_count > 0 else 0.0
        
        return {
            "uptime_seconds": round(uptime_seconds, 2),
            "ticks_received_total": self._ticks_received,
            "ticks_normalized": self._ticks_normalized,
            "ticks_validated": self._ticks_validated,
            "ticks_dropped_invalid": self._ticks_dropped,
            "average_processing_latency_ms": round(avg_latency, 3),
            "ticks_per_second_throughput": round(self._ticks_received / uptime_seconds, 2),
            "status": "healthy" if uptime_seconds > 0 else "degraded",
        }

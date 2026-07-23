import time
import logging
from typing import Dict, Any, List
from .models import AlertOccurrence

logger = logging.getLogger(__name__)

class NotificationPublisher:
    def __init__(self, storm_limit_seconds: float = 60.0):
        self.storm_limit_seconds = storm_limit_seconds
        # Maps config_id -> timestamp of last notification to prevent alert storms
        self._last_notification_times: Dict[str, float] = {}
        # Simple list of published messages for local websocket channel
        self.published_events: List[Dict[str, Any]] = []

    def publish_alert(self, occurrence: AlertOccurrence) -> bool:
        """
        Publishes alert triggers and sends to active channels (WebSocket, console/emails),
        preventing alert storms and repeated notifications.
        """
        config_id = occurrence.alert_config_id
        now = time.time()
        
        # Deduplication / Storm Limit check
        last_time = self._last_notification_times.get(config_id, 0.0)
        if now - last_time < self.storm_limit_seconds:
            logger.info(f"Notification suppressed for config {config_id} to avoid alert storm.")
            return False

        # Mark notification timestamp
        self._last_notification_times[config_id] = now
        
        # Build notification payload
        payload = {
            "event_type": "ALERT_TRIGGERED",
            "occurrence_id": occurrence.id,
            "alert_config_id": config_id,
            "priority": occurrence.evaluation_result.priority,
            "timestamp": occurrence.triggered_at,
            "instruments": occurrence.evaluation_result.instruments,
            "timeframes": occurrence.evaluation_result.timeframes,
            "evidence": occurrence.evaluation_result.supporting_evidence,
            "confidence": occurrence.evaluation_result.confidence
        }
        
        # Append to published alerts
        self.published_events.append(payload)
        logger.info(f"Published alert notification: {payload}")
        
        # Mocking email/SMS/webhook triggers
        # In future-ready architecture, this would publish to external queues
        return True

    def publish_screener_update(self, screener_id: str, results: List[Dict[str, Any]]) -> None:
        """
        Broadcasts scanner update results.
        """
        payload = {
            "event_type": "SCREENER_UPDATED",
            "screener_id": screener_id,
            "timestamp": time.time(),
            "count": len(results),
            "results": results
        }
        self.published_events.append(payload)
        logger.info(f"Published screener update for {screener_id} with {len(results)} matches.")

import time
import threading
import logging
from typing import Dict, List, Optional, Any, Callable
from .models import AlertConfig, AlertOccurrence, AlertStatus, ConditionEvaluationStatus
from .condition_engine import ConditionEvaluationEngine

logger = logging.getLogger(__name__)


class AlertRegistry:
    def __init__(self):
        self._configs: Dict[str, AlertConfig] = {}
        self._lock = threading.Lock()

    def register(self, config: AlertConfig) -> None:
        with self._lock:
            self._configs[config.id] = config

    def unregister(self, config_id: str) -> None:
        with self._lock:
            self._configs.pop(config_id, None)

    def get(self, config_id: str) -> Optional[AlertConfig]:
        with self._lock:
            return self._configs.get(config_id)

    def list_active(self) -> List[AlertConfig]:
        with self._lock:
            # Only monitor those that aren't archived/expired
            excluded = {AlertStatus.ARCHIVED, AlertStatus.EXPIRED}
            return [c for c in self._values() if c.status not in excluded]

    def _values(self) -> List[AlertConfig]:
        return list(self._configs.values())


class AlertManager:
    def __init__(self, registry: AlertRegistry):
        self.registry = registry
        # In-memory store for occurrences matching: occ_id -> AlertOccurrence
        self._occurrences: Dict[str, AlertOccurrence] = {}
        self._lock = threading.Lock()

    def add_occurrence(self, occurrence: AlertOccurrence) -> None:
        with self._lock:
            self._occurrences[occurrence.id] = occurrence

    def get_occurrence(self, occ_id: str) -> Optional[AlertOccurrence]:
        with self._lock:
            return self._occurrences.get(occ_id)

    def list_occurrences(self) -> List[AlertOccurrence]:
        with self._lock:
            return list(self._occurrences.values())

    def update_alert_status(self, config_id: str, status: AlertStatus) -> bool:
        """
        Updates the lifecycle status of an AlertConfig.
        """
        config = self.registry.get(config_id)
        if not config:
            return False
        config.status = status
        config.updated_at = time.time()
        return True

    def acknowledge_alert(self, occ_id: str) -> Optional[AlertOccurrence]:
        """
        Transitions alert lifecycle to ACKNOWLEDGED.
        """
        occ = self.get_occurrence(occ_id)
        if occ:
            occ.acknowledged_at = time.time()
            occ.status = AlertStatus.ACKNOWLEDGED
            self.update_alert_status(occ.alert_config_id, AlertStatus.ACKNOWLEDGED)
            return occ
        return None

    def snooze_alert(self, occ_id: str, snooze_seconds: int = 300) -> Optional[AlertOccurrence]:
        """
        Temporarily silences notifications for a specified snooze period (e.g. 5 minutes).
        """
        occ = self.get_occurrence(occ_id)
        if occ:
            occ.snooze_until = time.time() + snooze_seconds
            occ.status = AlertStatus.SNOOZED
            self.update_alert_status(occ.alert_config_id, AlertStatus.SNOOZED)
            return occ
        return None

    def resolve_alert(self, occ_id: str) -> Optional[AlertOccurrence]:
        """
        Marks alert as resolved/closed.
        """
        occ = self.get_occurrence(occ_id)
        if occ:
            occ.resolved_at = time.time()
            occ.status = AlertStatus.RESOLVED
            self.update_alert_status(occ.alert_config_id, AlertStatus.RESOLVED)
            return occ
        return None

    def evaluate_active_alerts(
        self,
        instruments: List[str],
        timeframes: List[str],
        context_provider: Callable[[str, str], Dict[str, Any]],
        on_trigger_callback: Optional[Callable[[AlertOccurrence], None]] = None
    ) -> List[AlertOccurrence]:
        """
        Checks active alert definitions against current market indicators context.
        """
        configs = self.registry.list_active()
        triggers = []
        now = time.time()

        for config in configs:
            # Check snooze timer
            latest_occ = self._get_latest_occurrence_for_config(config.id)
            if latest_occ and latest_occ.status == AlertStatus.SNOOZED:
                if latest_occ.snooze_until and now < latest_occ.snooze_until:
                    # Skip check while alert is snoozed
                    continue

            # Run evaluation on each instrument/timeframe combination
            for inst in instruments:
                for tf in timeframes:
                    try:
                        # Build context
                        context = context_provider(inst, tf)
                        
                        # Evaluate expression
                        result = ConditionEvaluationEngine.evaluate(
                            rule_id=config.id,
                            expression=config.expression,
                            instruments=[inst],
                            timeframes=[tf],
                            evaluation_context=context,
                            priority=config.priority
                        )
                        
                        if result.status == ConditionEvaluationStatus.TRIGGERED:
                            # Create occurrence
                            occ = AlertOccurrence(
                                alert_config_id=config.id,
                                evaluation_result=result,
                                triggered_at=now,
                                status=AlertStatus.TRIGGERED
                            )
                            self.add_occurrence(occ)
                            self.update_alert_status(config.id, AlertStatus.TRIGGERED)
                            triggers.append(occ)

                            # Fire callbacks
                            if on_trigger_callback:
                                on_trigger_callback(occ)
                                
                            # Stop checking other timeframes/instruments for this config in this cycle
                            break
                    except Exception as e:
                        logger.error(f"Rule evaluation error for config {config.name}: {e}")
                        continue
                else:
                    continue
                break

        return triggers

    def _get_latest_occurrence_for_config(self, config_id: str) -> Optional[AlertOccurrence]:
        with self._lock:
            config_occs = [o for o in self._occurrences.values() if o.alert_config_id == config_id]
            if not config_occs:
                return None
            return sorted(config_occs, key=lambda x: x.triggered_at, reverse=True)[0]

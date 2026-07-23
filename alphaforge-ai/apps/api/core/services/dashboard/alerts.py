import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class AlertPrioritizationEngine:
    """
    Categorizes, ranks, and prioritizes active system alerts.
    Organizes them into CRITICAL, HIGH, MEDIUM, and INFO buckets.
    """
    def prioritize_alerts(
        self,
        alerts: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Processes alerts and groups them by priority.
        An alert should be a dict: {"id": str, "type": str, "message": str, "priority": str}
        Valid types: PRICE, PORTFOLIO, RISK, NEWS, AI, GOAL
        """
        categorized = {
            "CRITICAL": [],
            "HIGH": [],
            "MEDIUM": [],
            "INFO": []
        }

        for alert in alerts:
            prio = alert.get("priority", "INFO").upper()
            if prio not in categorized:
                prio = "INFO"
            
            # Enrich alert meta if missing
            if "timestamp" not in alert:
                import time
                alert["timestamp"] = time.time()
                
            categorized[prio].append(alert)

        # Sort each list by timestamp descending (newest first)
        for key in categorized:
            categorized[key] = sorted(categorized[key], key=lambda x: x.get("timestamp", 0.0), reverse=True)

        total_active = sum(len(v) for v in categorized.values())
        
        # Calculate alert noise index (ratio of lower priority alerts to critical alerts)
        critical_count = len(categorized["CRITICAL"])
        total_prio = critical_count + len(categorized["HIGH"])
        noise_factor = round((total_active - total_prio) / total_active, 2) if total_active > 0 else 0.0

        return {
            "grouped_alerts": categorized,
            "total_active_count": total_active,
            "critical_count": critical_count,
            "noise_factor": noise_factor,
            "primary_alert": categorized["CRITICAL"][0] if categorized["CRITICAL"] else (categorized["HIGH"][0] if categorized["HIGH"] else None)
        }

alert_prioritization_engine = AlertPrioritizationEngine()

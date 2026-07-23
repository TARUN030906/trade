from typing import Dict, Any, List

class RootCauseAnalysisEngine:
    """Diagnoses infrastructure bottlenecks and dependency failures across ingested events logs."""

    @staticmethod
    def analyze_incident(alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Traces dependency alerts chains to establish prime failure reasons and assign confidence."""
        if not alerts:
            return {
                "detected_root_cause": "UNKNOWN_ERROR",
                "confidence_score": 0.0,
                "impacted_component": "NONE",
                "remediation_suggestion": "MANUAL_INVESTIGATION"
            }

        # Scan for signatures
        has_db_err = False
        has_cache_err = False
        has_provider_err = False
        has_bus_delay = False
        has_disk_full = False

        for a in alerts:
            msg = str(a.get("message", "")).upper()
            source = str(a.get("source", "")).upper()
            
            if "POSTGRES" in msg or "CONNECTION POOL" in msg or "DB_" in source or "DATABASE" in msg:
                has_db_err = True
            if "REDIS" in msg or "CACHE" in msg or "MEMCACHED" in msg:
                has_cache_err = True
            if "TIMEOUT" in msg or "PROVIDER" in msg or "EXTERNAL" in msg or "API" in msg:
                has_provider_err = True
            if "RABBITMQ" in msg or "KAFKA" in msg or "QUEUE" in msg or "DELAY" in msg:
                has_bus_delay = True
            if "DISK" in msg or "NOSPACE" in msg or "STORAGE" in msg:
                has_disk_full = True

        # Resolve primary cause
        if has_db_err:
            cause = "DATABASE_CONNECTION_EXHAUSTION"
            component = "POSTGRESQL"
            confidence = 0.92
            remedy = "RECLAIM_DB_CONNECTIONS"
        elif has_disk_full:
            cause = "DISK_STORAGE_LIMIT_BREACH"
            component = "STORAGE_NODE"
            confidence = 0.95
            remedy = "CLEANUP_DISK_LOGS"
        elif has_cache_err:
            cause = "REDIS_MEMORY_LIMIT_EVICTION"
            component = "CACHE_CLUSTER"
            confidence = 0.88
            remedy = "FLUSH_REDIS_CACHE"
        elif has_provider_err:
            cause = "EXTERNAL_PROVIDER_API_TIMEOUT"
            component = "THIRD_PARTY_GATEWAY"
            confidence = 0.85
            remedy = "FAILOVER_TO_BACKUP_PROVIDER"
        elif has_bus_delay:
            cause = "MESSAGE_BUS_BACKLOG_SWELL"
            component = "EVENT_BUS"
            confidence = 0.80
            remedy = "SCALE_CONSUMER_GROUP"
        else:
            cause = "GENERIC_APPLICATION_EXCEPTION"
            component = "API_SERVER"
            confidence = 0.60
            remedy = "RESTART_APPLICATION_SERVICE"

        return {
            "detected_root_cause": cause,
            "confidence_score": confidence,
            "impacted_component": component,
            "remediation_suggestion": remedy
        }

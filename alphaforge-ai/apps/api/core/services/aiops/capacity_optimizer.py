from typing import Dict, Any

class CapacityOptimizationEngine:
    """Audits telemetry patterns and outputs exact system sizing modifications recommendations."""

    @staticmethod
    def optimize_resources(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Examines resource consumption metrics and recommends rightsizing parameters."""
        cpu = float(metrics.get("cpu_usage_pct", 50.0))
        mem = float(metrics.get("memory_usage_pct", 50.0))
        db_conns = int(metrics.get("db_connection_count", 20))
        cache_alloc = float(metrics.get("cache_alloc_mb", 512.0))

        recommendations = []
        
        # CPU checks
        if cpu < 15.0:
            recommendations.append({"resource": "CPU", "action": "SCALE_IN", "details": f"CPU low usage ({cpu}%), recommend downscaling pods counts."})
        elif cpu > 80.0:
            recommendations.append({"resource": "CPU", "action": "SCALE_OUT", "details": f"CPU high usage ({cpu}%), scale pods counts."})
            
        # Memory checks
        if mem > 85.0:
            recommendations.append({"resource": "MEMORY", "action": "RESIZE_REQ", "details": f"Memory allocation near capacity ({mem}%), increase requests thresholds."})
            
        # DB Connection pool checks
        if db_conns > 80:
            recommendations.append({"resource": "DATABASE_CONNECTIONS", "action": "BOOST_POOL_SIZE", "details": f"Active DB connections ({db_conns}) nearing pool bounds."})
            
        # Cache capacity
        if cache_alloc > 1024.0 and mem < 40.0:
            recommendations.append({"resource": "CACHE_ALLOCATION", "action": "OPTIMIZE_KEYS", "details": "High cache allocation with low memory use; recommend tightening eviction policies."})

        return {
            "evaluation_timestamp": "now",
            "optimization_suggested": len(recommendations) > 0,
            "actions": recommendations
        }

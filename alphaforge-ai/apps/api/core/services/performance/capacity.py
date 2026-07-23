from typing import Dict, Any, List

class CapacityPlanningEngine:
    """
    Calculates CPU/Memory resource saturation, forecasts performance bottlenecks,
    and returns horizontal/vertical microservice deployment scaling blueprints.
    """
    def __init__(self):
        pass

    def evaluate_saturation_index(
        self, 
        cpu_pct: float, 
        memory_pct: float, 
        active_websockets: int, 
        max_websockets: int = 1000
    ) -> Dict[str, Any]:
        """
        Calculates a composite saturation index from system telemetry ratios
        to evaluate bottlenecks.
        """
        # Linear combination weighted index:
        # 40% CPU, 40% RAM, 20% WebSocket connections
        ws_ratio = active_websockets / max(max_websockets, 1)
        ws_pct = ws_ratio * 100
        
        saturation_score = (cpu_pct * 0.40) + (memory_pct * 0.40) + (ws_pct * 0.20)
        
        status = "NOMINAL"
        if saturation_score > 85.0:
            status = "CRITICAL"
        elif saturation_score > 60.0:
            status = "WARNING"

        return {
            "saturation_score_pct": round(saturation_score, 1),
            "status": status,
            "components": {
                "cpu_weight_pct": round(cpu_pct, 1),
                "memory_weight_pct": round(memory_pct, 1),
                "websocket_weight_pct": round(ws_pct, 1)
            }
        }

    def predict_bottleneck(self, metrics_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyzes historical trends to estimate time-to-saturation bottlenecks.
        """
        if len(metrics_history) < 2:
            return {"bottleneck_detected": False, "estimated_hours_to_saturation": 999.0}

        # Trend estimation
        first = metrics_history[0]
        last = metrics_history[-1]
        
        duration_seconds = last.get("timestamp", time_stamp()) - first.get("timestamp", time_stamp())
        duration_hours = max(0.001, duration_seconds / 3600.0)
        
        cpu_growth = last.get("cpu_pct", 0) - first.get("cpu_pct", 0)
        mem_growth = last.get("memory_pct", 0) - first.get("memory_pct", 0)

        # Rate per hour
        cpu_growth_rate = cpu_growth / duration_hours
        mem_growth_rate = mem_growth / duration_hours

        bottlenecks = []
        hours_to_sat = 999.0

        if cpu_growth_rate > 0:
            cpu_hours = (100.0 - last.get("cpu_pct", 0)) / cpu_growth_rate
            hours_to_sat = min(hours_to_sat, cpu_hours)
            if cpu_hours < 24:
                bottlenecks.append({
                    "resource": "CPU",
                    "hours_remaining": round(cpu_hours, 1),
                    "growth_rate_per_hour": round(cpu_growth_rate, 2)
                })

        if mem_growth_rate > 0:
            mem_hours = (100.0 - last.get("memory_pct", 0)) / mem_growth_rate
            hours_to_sat = min(hours_to_sat, mem_hours)
            if mem_hours < 24:
                bottlenecks.append({
                    "resource": "MEMORY",
                    "hours_remaining": round(mem_hours, 1),
                    "growth_rate_per_hour": round(mem_growth_rate, 2)
                })

        return {
            "bottleneck_detected": len(bottlenecks) > 0,
            "bottlenecks": bottlenecks,
            "estimated_hours_to_saturation": round(hours_to_sat, 1)
        }

    def suggest_optimal_scaling(
        self, 
        current_replicas: int, 
        saturation_score_pct: float
    ) -> Dict[str, Any]:
        """Recommends deployment scaling directions."""
        action = "KEEP_ALIVE"
        target_replicas = current_replicas

        if saturation_score_pct > 80.0:
            action = "SCALE_OUT_FAST"
            target_replicas = current_replicas + 2
        elif saturation_score_pct > 60.0:
            action = "SCALE_OUT"
            target_replicas = current_replicas + 1
        elif saturation_score_pct < 20.0 and current_replicas > 2:
            action = "SCALE_IN"
            target_replicas = current_replicas - 1

        return {
            "action": action,
            "current_replicas": current_replicas,
            "recommended_replicas": target_replicas,
            "reason": f"System saturation score is at {saturation_score_pct}%"
        }

def time_stamp() -> float:
    import time
    return time.time()

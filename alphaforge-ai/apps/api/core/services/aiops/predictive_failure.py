from typing import Dict, Any, List
import math

class PredictiveFailureEngine:
    """Predicts system outages, capacity breaches, and degradation signals using moving heuristics."""

    @staticmethod
    def predict_failure(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Calculates systems failure probability from latency triggers and hardware ratios."""
        error_rate = float(metrics.get("error_rate", 0.0))
        latency_ms = float(metrics.get("latency_ms", 100.0))

        # Basic failure probability heuristic
        prob = 0.05
        if error_rate > 0.05:
            prob += 0.40
        if latency_ms > 500.0:
            prob += 0.35
            
        prob = min(prob + (error_rate * 2.0), 0.99)
        
        return {
            "failure_predicted": prob > 0.50,
            "failure_probability": round(prob, 2),
            "trigger_metrics": ["error_rate" if error_rate > 0.05 else "latency_ms"] if prob > 0.50 else []
        }

    @staticmethod
    def detect_degradation(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Detects latency anomalies and SLA compliance warnings."""
        avg_latency = float(metrics.get("avg_latency_ms", 80.0))
        p99_latency = float(metrics.get("p99_latency_ms", 150.0))

        degraded = False
        ratio = p99_latency / max(avg_latency, 1.0)
        
        if ratio > 3.0 or p99_latency > 600.0:
            degraded = True

        return {
            "degradation_detected": degraded,
            "degradation_severity": "HIGH" if p99_latency > 800.0 else "MEDIUM" if degraded else "LOW",
            "p99_to_avg_ratio": round(ratio, 2)
        }

    @staticmethod
    def forecast_capacity(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Forecasts hours until resources hit capacity bounds under linear depletion assumption."""
        cpu_usage = float(metrics.get("cpu_usage_pct", 45.0))
        growth_rate_per_hour = float(metrics.get("cpu_growth_rate_per_hour", 1.5))

        remaining = 100.0 - cpu_usage
        hours_remaining = remaining / max(growth_rate_per_hour, 0.1)

        return {
            "capacity_metric": "CPU",
            "current_utilization": cpu_usage,
            "forecasted_exhaustion_hours": round(hours_remaining, 1),
            "exhaustion_predicted_24h": hours_remaining < 24.0
        }

    @staticmethod
    def predict_exhaustion(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Predicts memory/storage depletion probability based on allocation speed."""
        mem_pct = float(metrics.get("memory_usage_pct", 50.0))
        io_queue = float(metrics.get("io_queue_len", 1.0))

        prob = 0.01
        if mem_pct > 85.0:
            prob += 0.60
        if io_queue > 8.0:
            prob += 0.30

        return {
            "exhaustion_predicted": prob > 0.70,
            "exhaustion_probability": round(prob, 2),
            "mitigation_suggested": "SCALE_OUT" if prob > 0.70 else "NONE"
        }

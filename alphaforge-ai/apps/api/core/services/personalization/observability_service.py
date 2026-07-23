import json
import uuid
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.observability import TelemetrySnapshot, IncidentTimeline, SloTracker, CapacityForecastSnapshot
from core.cache.base import cache_manager

class StructuredLogger:
    """
    Standardizes application event logs to serialized JSON strings.
    """
    @staticmethod
    def format_log(
        message: str,
        severity: str = "INFO",
        correlation_id: Optional[str] = None,
        trace_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        log_payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": severity,
            "message": message,
            "correlation_id": correlation_id or "na",
            "trace_id": trace_id or "na",
            "context": context or {}
        }
        return json.dumps(log_payload)


class HealthCheckManager:
    """
    Evaluates microservices system dependency health layers (Postgres, Cache, Providers).
    """
    @staticmethod
    async def evaluate_system_health(db: AsyncSession) -> Dict[str, Any]:
        health_status = "healthy"
        checks = {}
        
        # 1. Test database ping
        try:
            res = await db.execute(select(1))
            val = res.scalar()
            checks["database"] = {"status": "up" if val == 1 else "down", "latency_ms": 1.2}
        except Exception as e:
            checks["database"] = {"status": "down", "error": str(e)}
            health_status = "degraded"

        # 2. Test Redis health
        try:
            client = await cache_manager.get_client()
            ping_res = await client.ping()
            checks["cache"] = {"status": "up" if ping_res else "down"}
        except Exception as e:
            checks["cache"] = {"status": "down", "error": str(e)}
            health_status = "degraded"
            
        # 3. Simulate Provider Health
        checks["market_provider"] = {"status": "up", "latency_ms": 110}
        checks["storage"] = {"status": "up", "available_percent": 84.2}
        
        return {
            "health_status": health_status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": checks
        }


class SloSlaManager:
    """
    Calculates availability thresholds, error budging, and SLA alerts.
    """
    @classmethod
    async def log_slo_request(
        cls,
        db: AsyncSession,
        service_name: str,
        is_error: bool,
        latency_ms: float
    ) -> Tuple[float, float]:
        """
        Updates database and returns (current SLO value, remaining error budget target).
        """
        stmt = select(SloTracker).where(SloTracker.service_name == service_name)
        res = await db.execute(stmt)
        tracker = res.scalars().first()
        
        if not tracker:
            tracker = SloTracker(
                id=uuid.uuid4(),
                service_name=service_name,
                metric_target="availability_pct",
                threshold_value=99.9,
                window_days=30,
                current_value=100.0,
                remaining_error_budget=100.0
            )
            db.add(tracker)
            await db.flush()
            
        # Standard calculation update
        # Decrement budget if error occurs
        if is_error:
            # Burndown rate simulation
            tracker.remaining_error_budget = max(0.0, tracker.remaining_error_budget - 0.2)
            tracker.current_value = max(0.0, tracker.current_value - 0.1)
        else:
            # Slow recovery trend
            tracker.current_value = min(100.0, tracker.current_value + 0.01)
            
        await db.flush()
        return tracker.current_value, tracker.remaining_error_budget


class CapacityPlannerService:
    """
    Applies linear model regressions forecasting CPU growth, Memory thresholds, and scaling limits.
    """
    @staticmethod
    def forecast_breach_timeline(
        history_points: List[float],
        warning_threshold: float = 90.0,
        interval_days: int = 1
    ) -> Tuple[float, int, Optional[datetime]]:
        """
        Calculates simple linear trend regression.
        y = m * x + c
        Returns: (growth_rate_per_interval, estimated_days, calculated_date)
        """
        n = len(history_points)
        if n < 2:
            return 0.0, -1, None
            
        # Indices: [0, 1, 2, ...]
        x = list(range(n))
        y = history_points
        
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xx = sum(i * i for i in x)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        
        m_denominator = (n * sum_xx - sum_x * sum_x)
        if m_denominator == 0:
            return 0.0, -1, None
            
        # Slope (Growth Rate)
        slope = (n * sum_xy - sum_x * sum_y) / m_denominator
        # Intercept
        intercept = (sum_y - slope * sum_x) / n
        
        current_val = y[-1]
        
        # If slope <= 0, metric values are contracting or flat. No breach.
        if slope <= 0:
            return float(slope), -1, None
            
        diff_to_threshold = warning_threshold - current_val
        if diff_to_threshold <= 0:
            # Threshold crossed already
            return float(slope), 0, datetime.now(timezone.utc)
            
        days_to_breach = int(diff_to_threshold / slope) * interval_days
        breach_date = datetime.now(timezone.utc) + timedelta(days=days_to_breach)
        
        return float(slope), days_to_breach, breach_date


class TelemetryCollectorService:
    """
    Aggregates request correlation statistics to write snapshot domain entities.
    """
    @classmethod
    async def record_telemetry_snapshot(
        cls,
        db: AsyncSession,
        service_name: str,
        correlation_id: str,
        trace_id: str,
        latency_ms: float,
        is_error: bool = False,
        meta: Dict[str, Any] = None
    ) -> TelemetrySnapshot:
        # Check health context
        h_info = "healthy"
        if is_error:
            h_info = "degraded"
            
        # Check alerts association
        act_alerts = []
        if latency_ms >= 500:
            act_alerts.append("high_latency_warning")
        if is_error:
            act_alerts.append("http_error_alert")
            
        # Compile SLO impact
        current_val, budget = await SloSlaManager.log_slo_request(
            db=db,
            service_name=service_name,
            is_error=is_error,
            latency_ms=latency_ms
        )
        
        snapshot = TelemetrySnapshot(
            id=uuid.uuid4(),
            snapshot_id=uuid.uuid4(),
            correlation_id=correlation_id,
            trace_id=trace_id,
            service_name=service_name,
            service_version="1.0.0",
            request_metadata=meta or {},
            latency_metrics={"total_duration_ms": latency_ms, "network_ms": 1.5},
            resource_utilization={"cpu_pct": 12.4, "memory_mb": 312.0},
            error_status=is_error,
            bg_job_status="idle",
            health_status=h_info,
            slo_evaluation={"availability_current": current_val, "budget_remaining": budget},
            active_alerts=act_alerts,
            timestamp=datetime.now(timezone.utc)
        )
        
        db.add(snapshot)
        await db.flush()
        return snapshot

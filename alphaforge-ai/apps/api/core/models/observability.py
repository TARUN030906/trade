import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class TelemetrySnapshot(Base, UUIDMixin):
    """
    Immutable representation of an application request/workflow telemetry snapshot.
    """
    __tablename__ = "platform_telemetry_snapshots"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(UUID, default=uuid.uuid4, unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    trace_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    
    service_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    service_version: Mapped[str] = mapped_column(String(20), nullable=False, default="1.0.0")
    
    request_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"method": "GET", "url": "/market/quote", "ip": "127.0.0.1"}
    latency_metrics: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)   # e.g. {"db_latency_ms": 12, "redis_latency_ms": 3, "total_duration_ms": 15}
    resource_utilization: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"cpu_pct": 14.5, "memory_mb": 420.0}
    
    error_status: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    bg_job_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True) # details on background worker state if applicable
    health_status: Mapped[str] = mapped_column(String(50), default="healthy", nullable=False) # healthy, degraded, offline
    
    slo_evaluation: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)  # e.g. {"latency_slo_passed": true, "error_budget_impact": 0.01}
    active_alerts: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)    # list of associated active alert names
    
    incident_association: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "snapshot_id": str(self.snapshot_id),
            "correlation_id": self.correlation_id,
            "trace_id": self.trace_id,
            "service_name": self.service_name,
            "service_version": self.service_version,
            "request_metadata": self.request_metadata,
            "latency_metrics": self.latency_metrics,
            "resource_utilization": self.resource_utilization,
            "error_status": self.error_status,
            "bg_job_status": self.bg_job_status,
            "health_status": self.health_status,
            "slo_evaluation": self.slo_evaluation,
            "active_alerts": self.active_alerts,
            "incident_association": str(self.incident_association) if self.incident_association else None,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class IncidentTimeline(Base, UUIDMixin, TimestampMixin):
    """
    Tracks operational outages, alert escalations, and SLA events logs.
    """
    __tablename__ = "platform_incident_timeline"

    incident_type: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. SLO_BREACH, API_DEGRADATION, OUTAGE
    severity: Mapped[str] = mapped_column(String(20), default="major", nullable=False) # minor, major, critical
    
    summary: Mapped[str] = mapped_column(String(255), nullable=False)
    root_cause: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False) # open, triaged, resolved
    
    started_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    events_log: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # list of timeline ticks: [{"time": "...", "msg": "..."}]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "incident_type": self.incident_type,
            "severity": self.severity,
            "summary": self.summary,
            "root_cause": self.root_cause,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "events_log": self.events_log,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None
        }


class SloTracker(Base, UUIDMixin, TimestampMixin):
    """
    Configures and evaluates service Service Level Objectives (SLOs) targets availability.
    """
    __tablename__ = "platform_slo_trackers"

    service_name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    metric_target: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. latency_p95_ms, availability_pct
    
    threshold_value: Mapped[float] = mapped_column(Float, nullable=False) # e.g. 200 (ms), 99.9 (%)
    window_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    
    current_value: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    remaining_error_budget: Mapped[float] = mapped_column(Float, default=100.0, nullable=False) # percent remaining

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "service_name": self.service_name,
            "metric_target": self.metric_target,
            "threshold_value": self.threshold_value,
            "window_days": self.window_days,
            "current_value": self.current_value,
            "remaining_error_budget": self.remaining_error_budget,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None
        }


class CapacityForecastSnapshot(Base, UUIDMixin):
    """
    Stores linear capacity estimates projections computed from growth telemetry averages.
    """
    __tablename__ = "platform_capacity_forecasts"

    resource_metric: Mapped[str] = mapped_column(String(100), nullable=False, index=True) # e.g. "db_storage_gb", "cpu_utilization_pct"
    current_value: Mapped[float] = mapped_column(Float, nullable=False)
    
    daily_growth_rate: Mapped[float] = mapped_column(Float, nullable=False) # regression slope
    warning_threshold: Mapped[float] = mapped_column(Float, nullable=False) # limit bounds
    
    estimated_days_to_breach: Mapped[int] = mapped_column(Integer, nullable=False) # -1 if negative slope
    forecasted_breach_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "resource_metric": self.resource_metric,
            "current_value": self.current_value,
            "daily_growth_rate": self.daily_growth_rate,
            "warning_threshold": self.warning_threshold,
            "estimated_days_to_breach": self.estimated_days_to_breach,
            "forecasted_breach_date": self.forecasted_breach_date.isoformat() if self.forecasted_breach_date else None,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }

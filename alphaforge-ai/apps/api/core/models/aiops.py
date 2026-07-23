import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class AIOpsIncident(Base, UUIDMixin, TimestampMixin):
    """Tracks active alerts, classification levels and incident state."""
    __tablename__ = "aiops_incidents"

    service_id = Column(String(100), nullable=False, index=True)
    severity = Column(String(50), nullable=False) # CRITICAL, WARNING, INFO
    status = Column(String(50), nullable=False, default="TRIGGERED") # TRIGGERED, DIAGNOSING, REMEDIATING, RESOLVED
    summary = Column(String(255), nullable=False)
    alerts_log = Column(JSON, nullable=False, default=list) # Raw list of ingested alerts/events

class AIOpsRemediationPolicy(Base, UUIDMixin, TimestampMixin):
    """Policies specifying automated operations thresholds and approval requirements."""
    __tablename__ = "aiops_remediation_policies"

    name = Column(String(100), unique=True, nullable=False)
    action_type = Column(String(100), nullable=False) # SERVICE_RESTART, CACHE_REFRESH, DB_RECOVER, SCALE_OUT
    auto_execute = Column(Boolean, default=False)
    conditions = Column(JSON, nullable=False, default=dict) # CPU limit, Connection count, etc.
    approvals_required = Column(Boolean, default=True)

class AIOpsMaintenancePeriod(Base, UUIDMixin, TimestampMixin):
    """Operational maintenance schedule for software upgrades and patches."""
    __tablename__ = "aiops_maintenance_periods"

    description = Column(String(255), nullable=False)
    target_service = Column(String(100), nullable=False)
    scheduled_time = Column(DateTime, nullable=False)
    duration_minutes = Column(JSON, nullable=False, default=dict) # Metadata e.g. {"duration": 60}
    health_checks = Column(JSON, nullable=False, default=list)

class AIOpsOperationalIntelligenceSnapshot(Base, TimestampMixin):
    """Immutable snapshot recording all telemetry inputs, RCA findings, and self-healing remediations."""
    __tablename__ = "aiops_operational_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_id = Column(String(100), nullable=True, index=True)
    service_id = Column(String(100), nullable=False)
    infra_region = Column(String(100), nullable=False)
    predicted_issue = Column(String(255), nullable=True)
    root_cause_confidence = Column(Float, nullable=False, default=0.0)
    recommended_remediation = Column(JSON, nullable=False, default=dict)
    approval_status = Column(String(50), nullable=False, default="PENDING") # PENDING, APPROVED, BYPASSED, REJECTED
    executed_action = Column(String(100), nullable=True)
    recovery_validation = Column(JSON, nullable=False, default=dict)
    performance_impact = Column(JSON, nullable=False, default=dict)
    resource_optimization_summary = Column(JSON, nullable=False, default=dict)
    knowledge_references = Column(JSON, nullable=False, default=dict)
    policy_evaluation = Column(JSON, nullable=False, default=dict)

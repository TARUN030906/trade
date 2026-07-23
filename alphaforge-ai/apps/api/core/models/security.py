import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class SecurityPolicy(Base, UUIDMixin, TimestampMixin):
    """
    Organization-level or workspace-level security policies config parameters.
    """
    __tablename__ = "platform_security_policies"

    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True, index=True)
    workspace_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    mfa_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    password_complexity: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"min_length": 12, "require_special": true}
    allowed_ip_ranges: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # whitelist list: ["192.168.1.1/24", ...]
    
    session_timeout_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    max_concurrent_sessions: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "workspace_id": str(self.workspace_id) if self.workspace_id else None,
            "name": self.name,
            "mfa_required": self.mfa_required,
            "password_complexity": self.password_complexity,
            "allowed_ip_ranges": self.allowed_ip_ranges,
            "session_timeout_minutes": self.session_timeout_minutes,
            "max_concurrent_sessions": self.max_concurrent_sessions,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None,
        }


class SystemSecret(Base, UUIDMixin, TimestampMixin):
    """
    Secure storing representing Vault metadata. Actual secrets are AES-256 encrypted.
    """
    __tablename__ = "platform_system_secrets"

    secret_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True) # e.g. "production.db.password"
    encrypted_value: Mapped[str] = mapped_column(String(1000), nullable=False) # Hex enc representations
    
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    last_rotated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    rotation_interval_days: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    
    secret_type: Mapped[str] = mapped_column(String(50), nullable=False, default="credential") # api_key, cert, db_cred
    metadata_fields: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "secret_key": self.secret_key,
            "version": self.version,
            "last_rotated_at": self.last_rotated_at.isoformat() if self.last_rotated_at else None,
            "rotation_interval_days": self.rotation_interval_days,
            "secret_type": self.secret_type,
            "metadata_fields": self.metadata_fields,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None,
        }


class SecurityIncident(Base, UUIDMixin):
    """
    Stores threat event detections parsed from request patterns.
    """
    __tablename__ = "platform_security_incidents"

    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True, index=True)
    severity: Mapped[str] = mapped_column(String(20), default="low", nullable=False) # low, medium, high, critical
    incident_type: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. brute_force, anomalous_login, api_abuse
    
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    src_ip: Mapped[str] = mapped_column(String(50), nullable=False)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False) # open, triaged, resolved, false_positive
    action_taken: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    triage_comment: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "severity": self.severity,
            "incident_type": self.incident_type,
            "description": self.description,
            "src_ip": self.src_ip,
            "user_id": str(self.user_id) if self.user_id else None,
            "status": self.status,
            "action_taken": self.action_taken,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "triage_comment": self.triage_comment,
        }


class SecurityPostureSnapshot(Base, UUIDMixin):
    """
    Immutable snapshot domain model of organization security health state.
    """
    __tablename__ = "platform_security_posture_snapshots"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(UUID, default=uuid.uuid4, unique=True, index=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID, nullable=False, index=True)
    workspace_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    
    active_security_policies: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # Policy Names list
    authentication_status: Mapped[str] = mapped_column(String(50), nullable=False, default="configured") # OIDC, standard
    
    mfa_coverage_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    active_sessions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    secrets_health_status: Mapped[str] = mapped_column(String(50), default="healthy", nullable=False) # warning, action_required
    encryption_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    compliance_controls_enabled: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"soc2": true, "gdpr": false}
    threat_summary: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"open_incidents": 2, "critical": 0}
    
    risk_score: Mapped[int] = mapped_column(Integer, default=100, nullable=False) # scale 0 to 100
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "snapshot_id": str(self.snapshot_id),
            "organization_id": str(self.organization_id),
            "workspace_id": str(self.workspace_id) if self.workspace_id else None,
            "active_security_policies": self.active_security_policies,
            "authentication_status": self.authentication_status,
            "mfa_coverage_pct": self.mfa_coverage_pct,
            "active_sessions_count": self.active_sessions_count,
            "secrets_health_status": self.secrets_health_status,
            "encryption_enabled": self.encryption_enabled,
            "compliance_controls_enabled": self.compliance_controls_enabled,
            "threat_summary": self.threat_summary,
            "risk_score": self.risk_score,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class SecurityAuditLogEntry(Base, UUIDMixin):
    """
    Hardened tamper-evident audit logs tracking access to secret items or changes to settings files.
    """
    __tablename__ = "platform_security_audit_logs"

    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True) # user performing action
    actor_email: Mapped[str] = mapped_column(String(100), nullable=False)
    
    action: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. rotate_secrets, update_policy, read_secret
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. config_file, system_secret, database
    
    details: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ip_address: Mapped[str] = mapped_column(String(50), nullable=False)
    
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "actor_id": str(self.actor_id) if self.actor_id else None,
            "actor_email": self.actor_email,
            "action": self.action,
            "resource_type": self.resource_type,
            "details": self.details,
            "ip_address": self.ip_address,
            "session_id": str(self.session_id) if self.session_id else None,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

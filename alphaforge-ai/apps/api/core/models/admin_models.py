import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class PlatformFeatureFlag(Base, UUIDMixin, TimestampMixin):
    """
    Features flags control for release rollouts and A/B test variations across organizations, workspaces, and users.
    """
    __tablename__ = "platform_feature_flags"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    percentage_rollout: Mapped[int] = mapped_column(Integer, default=100, nullable=False)  # 0 to 100
    
    # Specific targeted entities. Stores arrays of identifiers target scopes: ['ws-123', ...] etc.
    target_workspaces: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    target_organizations: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    target_users: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "is_enabled": self.is_enabled,
            "percentage_rollout": self.percentage_rollout,
            "target_workspaces": self.target_workspaces,
            "target_organizations": self.target_organizations,
            "target_users": self.target_users,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else datetime.utcnow().isoformat()
        }


class PlatformConfiguration(Base, UUIDMixin, TimestampMixin):
    """
    Global and organization dynamic configurations, runtime settings, quotas, and API limits.
    """
    __tablename__ = "platform_configurations"

    key: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    value: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "key": self.key,
            "value": self.value,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else datetime.utcnow().isoformat()
        }


class PlatformGovernanceSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    State aggregate snapshots capturing operational health, audit metrics, licensed user counters, and alerts.
    """
    __tablename__ = "platform_governance_snapshots"

    active_users: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active_licenses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enabled_feature_flags: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    policy_versions: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    configuration_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    
    # Platform operational health
    queue_health: Mapped[str] = mapped_column(String(50), default="Healthy", nullable=False)
    service_health_summary: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    audit_summary: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    security_posture_summary: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    operational_alerts: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    
    last_maintenance_window: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "active_users": self.active_users,
            "active_licenses": self.active_licenses,
            "enabled_feature_flags": self.enabled_feature_flags,
            "policy_versions": self.policy_versions,
            "configuration_version": self.configuration_version,
            "queue_health": self.queue_health,
            "service_health_summary": self.service_health_summary,
            "audit_summary": self.audit_summary,
            "security_posture_summary": self.security_posture_summary,
            "operational_alerts": self.operational_alerts,
            "last_maintenance_window": self.last_maintenance_window.isoformat() if self.last_maintenance_window else None,
            "timestamp": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class PlatformAuditLog(Base, UUIDMixin, TimestampMixin):
    """
    Tracking parameters for administrative audits, security actions and runtime flag toggles.
    """
    __tablename__ = "platform_audit_logs"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    user_email: Mapped[str] = mapped_column(String(255), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(100), nullable=False)
    
    old_value: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    new_value: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "user_email": self.user_email,
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "ip_address": self.ip_address,
            "timestamp": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class PlatformPolicy(Base, UUIDMixin, TimestampMixin):
    """
    RBAC mappings and customized enterprise restriction policies.
    """
    __tablename__ = "platform_policies"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    rules: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "name": self.name,
            "rules": self.rules,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else datetime.utcnow().isoformat()
        }

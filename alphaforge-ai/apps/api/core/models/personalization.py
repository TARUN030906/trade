import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class WorkspaceConfigSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable representation of complete workspace snapshot configuration,
    persisting user preferences, layouts, watchlists, theme and shortcuts.
    """
    __tablename__ = "workspace_config_snapshots"

    workspace_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    config_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    
    # Theme configuration
    theme: Mapped[str] = mapped_column(String(50), default="dark", nullable=False)
    
    # Store settings: display density, landing pages, timezone format, number formats, date formats
    preferences: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Grid locations, coordinates, dimensions, types of widgets
    dashboard_layouts: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Custom indicators, drawings, crosshairs and frames configurations
    chart_layouts: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Personal & custom smart watchlist configs
    watchlists: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Hotkeys mappings list
    shortcuts: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Individual widget specific settings
    widget_configs: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    # Initial setup configuration
    startup_configs: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    last_sync_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    device_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationship to history
    history: Mapped[list["WorkspaceConfigHistory"]] = relationship(
        "WorkspaceConfigHistory", back_populates="snapshot", cascade="all, delete-orphan"
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": str(self.id),
            "workspace_id": self.workspace_id,
            "user_id": str(self.user_id),
            "config_version": self.config_version,
            "theme": self.theme,
            "preferences": self.preferences,
            "dashboard_layouts": self.dashboard_layouts,
            "chart_layouts": self.chart_layouts,
            "watchlists": self.watchlists,
            "shortcuts": self.shortcuts,
            "widget_configs": self.widget_configs,
            "startup_configs": self.startup_configs,
            "last_sync_at": self.last_sync_at.isoformat() if self.last_sync_at else None,
            "device_metadata": self.device_metadata,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
        }

class WorkspaceConfigHistory(Base, UUIDMixin, TimestampMixin):
    """
    Tracks historical alterations diffs for revert and auditing operations.
    """
    __tablename__ = "workspace_config_history"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workspace_config_snapshots.id", ondelete="CASCADE"), nullable=False, index=True)
    workspace_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    config_version: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Delta diff details (LWW tracking or full snapshot duplicate)
    diff_data: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    device_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    snapshot: Mapped["WorkspaceConfigSnapshot"] = relationship("WorkspaceConfigSnapshot", back_populates="history")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "history_id": str(self.id),
            "snapshot_id": str(self.snapshot_id),
            "workspace_id": self.workspace_id,
            "config_version": self.config_version,
            "diff_data": self.diff_data,
            "device_metadata": self.device_metadata,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
        }


class UserDevice(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "user_devices"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    device_name: Mapped[str] = mapped_column(String(255), nullable=False)
    device_type: Mapped[str] = mapped_column(String(50), default="desktop", nullable=False)  # desktop, mobile, tablet
    is_trusted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    push_subscription: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "device_id": self.device_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
            "is_trusted": self.is_trusted,
            "push_subscription": self.push_subscription,
            "last_seen_at": self.last_seen_at.isoformat() if self.last_seen_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class DeviceSynchronizationSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "device_sync_snapshots"

    sync_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)
    device_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    workspace_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    client_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    op_log_version: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    pending_operations: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    sync_status: Mapped[str] = mapped_column(String(50), default="COMPLETED", nullable=False)  # IN_PROGRESS, COMPLETED, CONFLICT, FAILED
    conflict_summary: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    last_successful_sync: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    network_state: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    cache_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    data_freshness: Mapped[str] = mapped_column(String(50), default="FRESH", nullable=False)  # FRESH, STALE, OUT_OF_SYNC

    def to_dict(self) -> Dict[str, Any]:
        return {
            "sync_id": str(self.sync_id),
            "id": str(self.id),
            "device_id": self.device_id,
            "user_id": str(self.user_id),
            "workspace_id": self.workspace_id,
            "client_version": self.client_version,
            "op_log_version": self.op_log_version,
            "pending_operations": self.pending_operations,
            "sync_status": self.sync_status,
            "conflict_summary": self.conflict_summary,
            "last_successful_sync": self.last_successful_sync.isoformat() if self.last_successful_sync else None,
            "network_state": self.network_state,
            "cache_version": self.cache_version,
            "data_freshness": self.data_freshness,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
        }


class OfflineOperationLog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "offline_operation_logs"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    workspace_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    operation_type: Mapped[str] = mapped_column(String(50), nullable=False)  # CREATE, UPDATE, DELETE
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # watchlist, layout, preferences, chart_configurations, research_notes
    entity_id: Mapped[str] = mapped_column(String(100), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    client_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    op_log_version: Mapped[int] = mapped_column(Integer, nullable=False)
    is_synced: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sync_error: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "device_id": self.device_id,
            "workspace_id": self.workspace_id,
            "operation_type": self.operation_type,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "payload": self.payload,
            "client_timestamp": self.client_timestamp.isoformat(),
            "op_log_version": self.op_log_version,
            "is_synced": self.is_synced,
            "sync_error": self.sync_error,
        }


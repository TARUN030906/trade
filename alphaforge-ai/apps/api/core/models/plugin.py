import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    DateTime,
    JSON
)
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class PluginExecutionSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "plugin_execution_snapshots"

    plugin_id = Column(String(100), index=True, nullable=False)
    version = Column(String(30), default="1.0.0", nullable=False)
    publisher_id = Column(String(100), index=True, nullable=False)
    manifest_version = Column(String(30), default="1.0.0", nullable=False)
    
    granted_capabilities = Column(JSONB, nullable=False, default=list)  # e.g., ["MARKET_DATA_API", "PORTFOLIO_API"]
    active_permissions = Column(JSONB, nullable=False, default=dict)    # e.g., {"api_rate_limit": 100}
    
    runtime_state = Column(String(30), index=True, default="INSTALLED") # "ACTIVE", "INSTALLED", "INACTIVE", "ERROR"
    
    resource_usage = Column(JSONB, nullable=False, default=dict)        # e.g., {"cpu_pct": 0.12, "memory_mb": 24.5}
    api_call_metrics = Column(JSONB, nullable=False, default=dict)      # e.g., {"calls_count": 0, "errors_count": 0}
    error_log_summary = Column(JSONB, nullable=False, default=list)
    
    security_validation_status = Column(String(30), default="VALIDATED") # "VALIDATED", "EXPIRED", "INVALID"
    compatibility_version = Column(String(30), default="1.0.0")
    
    installation_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    last_execution_timestamp = Column(DateTime(timezone=True), nullable=True)

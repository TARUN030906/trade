import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    DateTime,
    JSON,
    Boolean
)
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class WorkflowDefinition(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "workflow_definitions"

    name = Column(String(100), index=True, nullable=False)
    version = Column(String(30), default="1.0.0", nullable=False)
    description = Column(String(300), nullable=True)
    status = Column(String(30), default="DRAFT", index=True, nullable=False) # "DRAFT", "ACTIVE", "ARCHIVED"
    definition_json = Column(JSONB, nullable=False, default=dict) # Details steps, tasks list configuration
    is_active = Column(Boolean, default=True, nullable=False)

class WorkflowDeployment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "workflow_deployments"

    workflow_id = Column(String(100), index=True, nullable=False)
    version = Column(String(30), nullable=False)
    environment = Column(String(30), default="PRODUCTION", index=True, nullable=False) # "STAGING", "PRODUCTION"
    status = Column(String(30), default="SUCCESS", nullable=False) # "SUCCESS", "FAILED"
    deployed_by = Column(String(100), nullable=True)

class WorkflowExecutionSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "workflow_execution_snapshots"

    workflow_id = Column(String(100), index=True, nullable=False)
    version = Column(String(30), default="1.0.0", nullable=False)
    execution_id = Column(String(100), unique=True, index=True, nullable=False)
    
    trigger_type = Column(String(50), index=True, nullable=False)        # "EVENT_DRIVEN", "SCHEDULED", "MANUAL", "RECURRING"
    trigger_payload = Column(JSONB, nullable=False, default=dict)       # Inbound trigger payload details
    
    current_state = Column(String(30), index=True, default="PENDING")   # "PENDING", "RUNNING", "COMPLETED", "FAILED", "WAITING_APPROVAL"
    
    step_history = Column(JSONB, nullable=False, default=list)          # Traces executed steps and durations
    input_variables = Column(JSONB, nullable=False, default=dict)
    output_variables = Column(JSONB, nullable=False, default=dict)
    
    retry_count = Column(Integer, default=0, nullable=False)
    approval_state = Column(JSONB, nullable=False, default=dict)        # Track approvals decision metadata
    failure_reason = Column(String(1000), nullable=True)
    execution_metrics = Column(JSONB, nullable=False, default=dict)     # e.g., {"total_duration_ms": 120}
    
    started_timestamp = Column(DateTime(timezone=True), nullable=False)
    completed_timestamp = Column(DateTime(timezone=True), nullable=True)
    correlation_id = Column(String(100), index=True, nullable=True)
    
    last_update_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)

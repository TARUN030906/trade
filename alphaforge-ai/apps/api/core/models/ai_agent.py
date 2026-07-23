import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Text, Float, Integer, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class AgentRegistryRecord(Base, UUIDMixin, TimestampMixin):
    """
    Registry record defining active specialized agents metadata.
    """
    __tablename__ = "agent_registry_records"

    agent_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    agent_name: Mapped[str] = mapped_column(String(255), nullable=False)
    agent_version: Mapped[str] = mapped_column(String(50), nullable=False)
    capabilities: Mapped[list] = mapped_column(JSONB, nullable=False, default=list) # e.g. ["task_planning", "memory"]
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False) # active, deprecated, paused

class AgentTask(Base, UUIDMixin, TimestampMixin):
    """
    Represents an orchestration task containing subtask DAG chains.
    """
    __tablename__ = "agent_tasks"

    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("agent_tasks.id", ondelete="CASCADE"), nullable=True)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False) # pending, running, completed, failed, paused
    assigned_agent_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    dependencies: Mapped[list] = mapped_column(JSONB, nullable=True, default=list) # List of UUID string keys
    output_result: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    subtasks: Mapped[List["AgentTask"]] = relationship("AgentTask", back_populates="parent", cascade="all, delete-orphan")
    parent: Mapped[Optional["AgentTask"]] = relationship("AgentTask", back_populates="subtasks", remote_side="AgentTask.id")
    snapshots: Mapped[List["AgentExecutionSnapshot"]] = relationship("AgentExecutionSnapshot", back_populates="task", cascade="all, delete-orphan")

class AgentExecutionSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable Agent Execution Snapshot domain model for AI agent audits.
    """
    __tablename__ = "agent_execution_snapshots"

    parent_task_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("agent_tasks.id", ondelete="SET NULL"), nullable=True)
    agent_id: Mapped[str] = mapped_column(String(100), nullable=False)
    agent_version: Mapped[str] = mapped_column(String(50), nullable=False)
    assigned_objective: Mapped[str] = mapped_column(Text, nullable=False)
    input_context: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    retrieved_knowledge_sources: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    tools_invoked: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    memory_references: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    reasoning_summary: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    policy_validation_result: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    risk_assessment: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    execution_duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    resource_usage: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # { memory_kb, tokens_used }
    human_approval_state: Mapped[str] = mapped_column(String(50), default="not_required", nullable=False) # not_required, pending, approved, rejected
    final_outcome: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    task: Mapped[Optional["AgentTask"]] = relationship("AgentTask", back_populates="snapshots")

class HumanApprovalRequest(Base, UUIDMixin, TimestampMixin):
    """
    Pending actions or recommendations requiring manual reviewer approval.
    """
    __tablename__ = "agent_human_approval_requests"

    snapshot_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("agent_execution_snapshots.id", ondelete="SET NULL"), nullable=True)
    escalated_by_agent_id: Mapped[str] = mapped_column(String(100), nullable=False)
    action_type: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. execute_trade, rotate_key, bypass_protection
    action_details: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    risk_level: Mapped[str] = mapped_column(String(50), default="medium", nullable=False) # low, medium, high, critical
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False) # pending, approved, rejected
    reviewer_comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

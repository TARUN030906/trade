import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import String, ForeignKey, Boolean, DateTime, Text, UniqueConstraint, Integer, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin, SoftDeleteMixin, VersionMixin

# ---------------------------------------------------------------------------
# Collaboration Event Model (Domain Event Foundation)
# ---------------------------------------------------------------------------

class CollaborationEvent(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "collaboration_events"

    workspace_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True, index=True
    )
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # create, edit, comment, share, etc.
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    previous_version: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    new_version: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    additional_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    visibility_scope: Mapped[str] = mapped_column(String(50), default="workspace", nullable=False)
    audit_ref: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)


# ---------------------------------------------------------------------------
# Collaboration Comments (Supports Threaded, Inline, Resolved, Pinned Comments)
# ---------------------------------------------------------------------------

class CollaborationComment(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "collaboration_comments"

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("collaboration_comments.id", ondelete="CASCADE"), nullable=True, index=True
    )
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    additional_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)  # Mentions, inline coordinates, text anchors

    # Relationships
    author: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    replies: Mapped[List["CollaborationComment"]] = relationship(
        "CollaborationComment",
        back_populates="parent",
        cascade="all, delete-orphan",
        order_by="CollaborationComment.created_at.asc()"
    )
    parent: Mapped[Optional["CollaborationComment"]] = relationship(
        "CollaborationComment",
        back_populates="replies",
        remote_side="CollaborationComment.id"
    )


# ---------------------------------------------------------------------------
# Resource Sharing Settings
# ---------------------------------------------------------------------------

class SharedResource(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "shared_resources"

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    shared_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    access_level: Mapped[str] = mapped_column(String(50), default="viewer", nullable=False)  # owner, administrator, editor, reviewer, commenter, viewer
    visibility: Mapped[str] = mapped_column(String(50), default="workspace", nullable=False)  # personal, shared, organization, research_team, read_only, template
    additional_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    shared_by_user: Mapped["User"] = relationship("User", foreign_keys=[shared_by])

    __table_args__ = (
        UniqueConstraint("workspace_id", "resource_type", "resource_id", name="uq_shared_resource"),
    )


# ---------------------------------------------------------------------------
# Review Workflows & Version History
# ---------------------------------------------------------------------------

class ReviewWorkflow(Base, UUIDMixin, TimestampMixin, VersionMixin):
    __tablename__ = "review_workflows"

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False, index=True)  # draft, in_review, approved, rejected, archived
    version_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    current_version: Mapped[str] = mapped_column(String(255), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    approvals: Mapped[List["ResourceApproval"]] = relationship(
        "ResourceApproval", back_populates="workflow", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("workspace_id", "resource_type", "resource_id", name="uq_review_workflow"),
    )


# ---------------------------------------------------------------------------
# Resource Approvals
# ---------------------------------------------------------------------------

class ResourceApproval(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "resource_approvals"

    workflow_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("review_workflows.id", ondelete="CASCADE"), nullable=False, index=True
    )
    approver_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)  # pending, approved, rejected
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    workflow: Mapped["ReviewWorkflow"] = relationship("ReviewWorkflow", back_populates="approvals")
    approver: Mapped["User"] = relationship("User", foreign_keys=[approver_id])

    __table_args__ = (
        UniqueConstraint("workflow_id", "approver_id", name="uq_workflow_approver"),
    )


# ---------------------------------------------------------------------------
# Knowledge Library Items
# ---------------------------------------------------------------------------

class KnowledgeItem(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "knowledge_items"

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="research_note", nullable=False, index=True)  # research_note, best_practice, strategy_doc, market_observation, template
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    additional_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])

import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import String, Text, JSON, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base, UUIDMixin, TimestampMixin

class DataLakeRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "data_lake_records"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    data_type: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "News", "Research", "CorporateAction"
    source_system: Mapped[str] = mapped_column(String(100), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(nullable=False, default=0)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    
    # Governance metadata
    classification_level: Mapped[str] = mapped_column(String(50), default="INTERNAL", nullable=False)
    retention_period_days: Mapped[int] = mapped_column(nullable=False, default=365)
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True) if "users" in Base.metadata.tables else mapped_column(nullable=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Metadata payloads
    raw_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)


class GraphEntity(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "graph_entities"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "Company", "Stock", "Executive"
    external_ref_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # SEC CIK, Bloomberg Ticker, etc.
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    properties: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    
    # Embeddings reference
    vector_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    data_quality_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)


class GraphRelationship(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "graph_relationships"

    source_entity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("graph_entities.id", ondelete="CASCADE"), nullable=False)
    target_entity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("graph_entities.id", ondelete="CASCADE"), nullable=False)
    relationship_type: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "Supplier", "Competitor"
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    properties: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    source_entity = relationship("GraphEntity", foreign_keys=[source_entity_id], backref="out_relations")
    target_entity = relationship("GraphEntity", foreign_keys=[target_entity_id], backref="in_relations")


class KnowledgeSnapshot(Base, UUIDMixin, TimestampMixin):
    """Immutable Knowledge Snapshot capture for consistent and auditable RAG responses."""
    __tablename__ = "knowledge_snapshots"

    entity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("graph_entities.id", ondelete="CASCADE"), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    source_systems: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    relationship_graph_version: Mapped[str] = mapped_column(String(50), nullable=False)
    embedding_version: Mapped[str] = mapped_column(String(50), nullable=False)
    metadata_version: Mapped[str] = mapped_column(String(50), nullable=False)
    classification_level: Mapped[str] = mapped_column(String(50), default="INTERNAL", nullable=False)
    lineage_info: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    retrieval_confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    citation_references: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    data_quality_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    last_synchronization_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    governance_status: Mapped[str] = mapped_column(String(50), default="VERIFIED", nullable=False)


class KnowledgeAuditTrail(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "knowledge_audit_trails"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "QUERY", "EXTRACT", "GOVERNANCE"
    resource_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False)
    access_granted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    classification_checked: Mapped[str] = mapped_column(String(50), nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)

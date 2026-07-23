import uuid
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy import String, ForeignKey, Boolean, DateTime, Text, Integer, Float, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class ResearchWorkspace(Base, UUIDMixin, TimestampMixin):
    """
    Quant research workspace defining access boundaries, project templates,
    and associated artifact catalogs.
    """
    __tablename__ = "research_workspaces"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    workspace_type: Mapped[str] = mapped_column(String(50), default="PRIVATE") # PRIVATE, TEAM, ORGANIZATION, SHARED, ARCHIVED, TEMPLATE
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_template: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    datasets: Mapped[List["DatasetRegistry"]] = relationship("DatasetRegistry", back_populates="workspace", cascade="all, delete-orphan")
    experiments: Mapped[List["ResearchExperiment"]] = relationship("ResearchExperiment", back_populates="workspace", cascade="all, delete-orphan")
    notebooks: Mapped[List["ResearchNotebook"]] = relationship("ResearchNotebook", back_populates="workspace", cascade="all, delete-orphan")
    reports: Mapped[List["ResearchReport"]] = relationship("ResearchReport", back_populates="workspace", cascade="all, delete-orphan")


class DatasetRegistry(Base, UUIDMixin, TimestampMixin):
    """
    Registry of unique datasets used in quant simulations and backtests.
    """
    __tablename__ = "dataset_registries"

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_workspaces.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    data_type: Mapped[str] = mapped_column(String(50), nullable=False) # OHLCV, Alternative, OrderBook, Sentiment
    import_source: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. CSV, S3, Binance, YahooFinance
    schema_definition: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"timestamp": "datetime", "close": "float"}
    current_version_str: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)

    workspace: Mapped["ResearchWorkspace"] = relationship("ResearchWorkspace", back_populates="datasets")
    versions: Mapped[List["DatasetVersion"]] = relationship("DatasetVersion", back_populates="dataset", cascade="all, delete-orphan")


class DatasetVersion(Base, UUIDMixin, TimestampMixin):
    """
    Immutable representation of an ingested dataset version snapshot.
    """
    __tablename__ = "dataset_versions"

    dataset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dataset_registries.id", ondelete="CASCADE"), nullable=False)
    version_str: Mapped[str] = mapped_column(String(50), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    checksum: Mapped[str] = mapped_column(String(255), nullable=False)
    schema_evolution: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Details changes from previous version
    metadata_stats: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. Row count, date ranges, null counts
    lineage_parent_ids: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list) # List of UUID strings

    dataset: Mapped["DatasetRegistry"] = relationship("DatasetRegistry", back_populates="versions")
    features: Mapped[List["FeaturePipeline"]] = relationship("FeaturePipeline", back_populates="dataset_version", cascade="all, delete-orphan")
    snapshots: Mapped[List["ResearchExperimentSnapshot"]] = relationship("ResearchExperimentSnapshot", back_populates="dataset_version", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("dataset_id", "version_str", name="uq_dataset_version"),
    )


class FeaturePipeline(Base, UUIDMixin, TimestampMixin):
    """
    Feature pipeline transformation definition records.
    """
    __tablename__ = "feature_pipelines"

    dataset_version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dataset_versions.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    pipeline_definition: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"lags": [1, 5], "ma_windows": [20, 50]}
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE") # ACTIVE, DEPRECATED

    dataset_version: Mapped["DatasetVersion"] = relationship("DatasetVersion", back_populates="features")
    snapshots: Mapped[List["ResearchExperimentSnapshot"]] = relationship("ResearchExperimentSnapshot", back_populates="feature_pipeline", cascade="all, delete-orphan")


class ResearchExperiment(Base, UUIDMixin, TimestampMixin):
    """
    State tracker mapping a quant experiment's logical executions.
    """
    __tablename__ = "research_experiments"

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_workspaces.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parent_experiment_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="RUNNING", nullable=False) # RUNNING, COMPLETED, FAILED

    workspace: Mapped["ResearchWorkspace"] = relationship("ResearchWorkspace", back_populates="experiments")
    snapshots: Mapped[List["ResearchExperimentSnapshot"]] = relationship("ResearchExperimentSnapshot", back_populates="experiment", cascade="all, delete-orphan")


class ResearchExperimentSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable snapshot containing reproducible information of an experiment pipeline path.
    """
    __tablename__ = "research_experiment_snapshots"

    experiment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_experiments.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_workspaces.id", ondelete="CASCADE"), nullable=False)
    dataset_version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dataset_versions.id", ondelete="CASCADE"), nullable=False)
    feature_pipeline_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("feature_pipelines.id", ondelete="CASCADE"), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    hypervalues: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    
    # Validation & backtesting performance metrics
    training_metrics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. loss, accuracy
    validation_metrics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. precision, recall, f1
    backtest_metrics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. Sharpe, Sortino, Max drawdown
    benchmark_comparison: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # comparison to S&P 500 or baseline
    
    generated_artifacts: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list) # list of paths to weights/charts
    execution_environment: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # platform specs, python version
    researchers: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list) # List of researcher UUIDs/names
    
    review_status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # PENDING, APPROVED, CHANGES_REQUESTED
    publication_status: Mapped[str] = mapped_column(String(50), default="DRAFT", nullable=False) # DRAFT, PUBLISHED
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    experiment: Mapped["ResearchExperiment"] = relationship("ResearchExperiment", back_populates="snapshots")
    dataset_version: Mapped["DatasetVersion"] = relationship("DatasetVersion", back_populates="snapshots")
    feature_pipeline: Mapped["FeaturePipeline"] = relationship("FeaturePipeline", back_populates="snapshots")
    reviews: Mapped[List["ResearchReview"]] = relationship("ResearchReview", back_populates="snapshot", cascade="all, delete-orphan")


class ResearchNotebook(Base, UUIDMixin, TimestampMixin):
    """
    Jupyter-ready JSON notebook descriptor containing quantitative notes, code cells, and outputs.
    """
    __tablename__ = "research_notebooks"

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_workspaces.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    content_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # Jupyter notebook structure (cells, metadata)
    kernel_state: Mapped[str] = mapped_column(String(50), default="IDLE", nullable=False)

    workspace: Mapped["ResearchWorkspace"] = relationship("ResearchWorkspace", back_populates="notebooks")
    versions: Mapped[List["NotebookVersion"]] = relationship("NotebookVersion", back_populates="notebook", cascade="all, delete-orphan")


class NotebookVersion(Base, UUIDMixin, TimestampMixin):
    """
    Version checkpoints for Jupyter-ready research notebooks.
    """
    __tablename__ = "notebook_versions"

    notebook_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_notebooks.id", ondelete="CASCADE"), nullable=False)
    checkpoint_name: Mapped[str] = mapped_column(String(100), nullable=False)
    content_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    commit_message: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    notebook: Mapped["ResearchNotebook"] = relationship("ResearchNotebook", back_populates="versions")


class ResearchReview(Base, UUIDMixin, TimestampMixin):
    """
    Peer reviews, comments, and approvals for reproducible experiment snapshots.
    """
    __tablename__ = "research_reviews"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_experiment_snapshots.id", ondelete="CASCADE"), nullable=False)
    reviewer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    review_status: Mapped[str] = mapped_column(String(50), nullable=False) # APPROVED, CHANGES_REQUESTED, COMMENTED
    comments: Mapped[str] = mapped_column(Text, nullable=False)
    changes_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # details what features to adjust

    snapshot: Mapped["ResearchExperimentSnapshot"] = relationship("ResearchExperimentSnapshot", back_populates="reviews")


class ResearchReport(Base, UUIDMixin, TimestampMixin):
    """
    Published PDF research papers and backtest reports generated from validated experiment snapshots.
    """
    __tablename__ = "research_reports"

    workspace_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("research_workspaces.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    doc_path: Mapped[str] = mapped_column(String(500), nullable=False) # PDF file store location
    author_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    metadata_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # references to matching snapshots, versions

    workspace: Mapped["ResearchWorkspace"] = relationship("ResearchWorkspace", back_populates="reports")

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Text, Float, Integer, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class CustomBenchmarkRecord(Base, UUIDMixin, TimestampMixin):
    """
    Metadata registry for native and custom/blended investment benchmarks.
    """
    __tablename__ = "custom_benchmark_records"

    benchmark_name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    index_ticker: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. ^NSEI, ^NSE500, BANKNIFTY
    is_blended: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    blend_weights: Mapped[dict] = mapped_column(JSONB, nullable=True, default=dict) # { "^NSEI": 0.6, "^BSESN": 0.4 }
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class PerformanceAnalyticsSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable Performance Analytics Snapshot domain model for professional audits.
    """
    __tablename__ = "performance_analytics_snapshots"

    portfolio_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    benchmark_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("custom_benchmark_records.id", ondelete="SET NULL"), nullable=True)
    analysis_period: Mapped[str] = mapped_column(String(50), default="daily", nullable=False) # daily, monthly, annual, rolling
    
    total_return: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    annualized_return: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    alpha: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    beta: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    sharpe_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    sortino_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    maximum_drawdown: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    
    attribution_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # { "allocation_effect", "selection_effect" }
    factor_exposure_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # { "size", "value", "momentum" }
    execution_quality_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # { "slippage", "shortfall" }
    benchmark_comparison: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    confidence_status: Mapped[str] = mapped_column(String(55), default="calculated", nullable=False) # calculated, verified, flagged
    calculation_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    benchmark: Mapped[Optional["CustomBenchmarkRecord"]] = relationship("CustomBenchmarkRecord")

class PortfolioAttributionLog(Base, UUIDMixin, TimestampMixin):
    """
    Granular sector level attribution logs calculating Brinson effects.
    """
    __tablename__ = "portfolio_attribution_logs"

    snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("performance_analytics_snapshots.id", ondelete="CASCADE"), nullable=False)
    sector_name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    portfolio_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    benchmark_weight: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    portfolio_return: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    benchmark_return: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    
    allocation_effect: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    selection_effect: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    interaction_effect: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_attribution_effect: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

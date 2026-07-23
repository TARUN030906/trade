import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import String, ForeignKey, DateTime, Text, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from pydantic import BaseModel, Field

from core.models.base import Base, UUIDMixin, TimestampMixin

# ==========================================================
# SQLALCHEMY DATABASE MODELS
# ==========================================================

class BIAnalyticsSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Central database model storing aggregated core indices state for BI dashboards.
    """
    __tablename__ = "bi_analytics_snapshots"

    workspace_id: Mapped[str] = mapped_column(String(100), nullable=False)
    snapshot_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. EXECUTIVE, RISK, PORTFOLIO
    time_range: Mapped[str] = mapped_column(String(50), default="1d") # e.g. 1d, 7d, 30d
    
    # Store aggregated JSON indicators
    portfolio_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    trading_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    strategy_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    risk_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    market_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    alert_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    system_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    custom_kpis: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    performance_metrics: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    calculation_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    
    data_freshness: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


class UserDashboard(Base, UUIDMixin, TimestampMixin):
    """
    Configured user dashboard workspace containing relative grids layouts.
    """
    __tablename__ = "user_dashboards"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    dashboard_type: Mapped[str] = mapped_column(String(50), default="CUSTOM") # EXECUTIVE, TRADING, etc.
    layout_grid: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # React grid json positions
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    widgets: Mapped[List["DashboardWidget"]] = relationship("DashboardWidget", back_populates="dashboard", cascade="all, delete-orphan")


class DashboardWidget(Base, UUIDMixin, TimestampMixin):
    """
   # Individual widget configurations attached to a grid.
    """
    __tablename__ = "dashboard_widgets"

    dashboard_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_dashboards.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    widget_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. KPI, CHART, TABLE, Treemap, Distribution
    config: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # visual indicators options

    dashboard: Mapped["UserDashboard"] = relationship("UserDashboard", back_populates="widgets")


class DashboardSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable snapshot of the entire dashboard for consistency, historical logging, and fast rendering.
    """
    __tablename__ = "dashboard_snapshots"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    portfolio_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    daily_pnl: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    unrealized_pnl: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ai_confidence_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    active_alerts: Mapped[int] = mapped_column(nullable=False, default=0)
    
    market_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    top_recommendations: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # list of dict
    goal_progress: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # list of dict
    system_health: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # dict
    generated_insights: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # list of dict
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)


# ==========================================================
# PYDANTIC DOMAIN SNAPSHOT SCHEMAS
# ==========================================================

class AnalyticsSnapshotPackage(BaseModel):
    """
    Standardized snapshot domain object used transitively across reports/exports/frontend.
    """
    snapshot_id: str
    workspace_id: str
    snapshot_type: str
    time_range: str
    portfolio_kpis: Dict[str, Any] = Field(default_factory=dict)
    trading_kpis: Dict[str, Any] = Field(default_factory=dict)
    strategy_kpis: Dict[str, Any] = Field(default_factory=dict)
    risk_kpis: Dict[str, Any] = Field(default_factory=dict)
    market_kpis: Dict[str, Any] = Field(default_factory=dict)
    alert_kpis: Dict[str, Any] = Field(default_factory=dict)
    system_kpis: Dict[str, Any] = Field(default_factory=dict)
    custom_kpis: Dict[str, Any] = Field(default_factory=dict)
    performance_metrics: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float
    data_freshness: float
    calculation_metadata: Dict[str, Any] = Field(default_factory=dict)


class DashboardSnapshotModel(BaseModel):
    """
    Pydantic schema representing the complete immutable dashboard snapshot.
    """
    snapshot_id: str
    user_id: str
    portfolio_value: float
    daily_pnl: float
    unrealized_pnl: float
    risk_score: float
    ai_confidence_score: float
    active_alerts: int
    market_summary: Optional[str] = None
    top_recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    goal_progress: List[Dict[str, Any]] = Field(default_factory=list)
    system_health: Dict[str, Any] = Field(default_factory=dict)
    generated_insights: List[Dict[str, Any]] = Field(default_factory=list)
    timestamp: float

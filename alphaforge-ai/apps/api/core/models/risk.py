import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy import (
    Column,
    String,
    Float,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    JSON
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base, UUIDMixin, TimestampMixin

class RiskPolicy(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "risk_policies"

    workspace_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    name = Column(String(100), nullable=False)
    
    # Risk parameters
    max_position_size = Column(Float, default=0.20, nullable=False)  # max size of any single position as fraction of portfolio
    max_daily_loss_pct = Column(Float, default=0.05, nullable=False)
    max_portfolio_loss_pct = Column(Float, default=0.15, nullable=False)
    max_drawdown_pct = Column(Float, default=0.20, nullable=False)
    max_sector_exposure_pct = Column(Float, default=0.30, nullable=False)
    max_leverage = Column(Float, default=3.0, nullable=False)
    max_concurrent_positions = Column(Integer, default=15, nullable=False)
    
    is_active = Column(Boolean, default=True, nullable=False)


class RiskAssessmentSnapshot(Base, UUIDMixin):
    __tablename__ = "risk_assessment_snapshots"

    portfolio_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    workspace_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Core exposures
    gross_exposure = Column(Float, nullable=False, default=0.0)
    net_exposure = Column(Float, nullable=False, default=0.0)
    sector_exposure = Column(JSONB, nullable=False, default=dict)    # e.g., {"Technology": 0.25, ...}
    asset_allocation = Column(JSONB, nullable=False, default=dict)   # e.g., {"Equity": 0.80, "Cash": 0.20}

    # Statistical Metrics
    var_metrics = Column(JSONB, nullable=False, default=dict)        # e.g., {"var_historical_95": X, "var_parametric_95": Y, ...}
    diversification_score = Column(Float, nullable=False, default=0.0)

    # Violations / Recommendations
    policy_violations = Column(JSONB, nullable=False, default=list) # e.g., [{"rule": "max_drawdown", "detail": "..."}]
    scenario_analysis = Column(JSONB, nullable=False, default=dict)  # e.g., {"Market Crash": {"pnl_impact": -5000, ...}}
    stress_test = Column(JSONB, nullable=False, default=dict)        # e.g., {"margin_impact": 0.35, "breached": true}

    # Risk Judgment
    overall_risk_score = Column(Float, nullable=False, default=0.0)  # scale 0 to 100
    confidence = Column(Float, nullable=False, default=1.0)
    mitigation_recommendations = Column(JSONB, nullable=False, default=list)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

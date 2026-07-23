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

from core.models.base import Base, UUIDMixin, TimestampMixin

class PortfolioConstraint(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "portfolio_constraints"

    portfolio_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    workspace_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    
    min_weight = Column(Float, default=0.0, nullable=False)
    max_weight = Column(Float, default=1.0, nullable=False)
    
    sector_limits = Column(JSONB, nullable=False, default=dict)       # e.g., {"Technology": 0.40, ...}
    asset_class_limits = Column(JSONB, nullable=False, default=dict)  # e.g., {"Equity": 0.80, ...}
    
    leverage_limit = Column(Float, default=1.0, nullable=False)
    max_turnover = Column(Float, default=0.20, nullable=False)        # Max turnover fraction on rebalance
    max_transaction_cost = Column(Float, default=500.0, nullable=False)
    
    custom_rules = Column(JSONB, nullable=False, default=dict)
    is_active = Column(Boolean, default=True, nullable=False)


class OptimizationProposal(Base, UUIDMixin):
    __tablename__ = "optimization_proposals"

    portfolio_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    workspace_id = Column(UUID(as_uuid=True), index=True, nullable=False)

    objective_function = Column(String(100), nullable=False)
    optimization_model = Column(String(50), nullable=False)  # e.g. "MVO", "Risk Parity", "Min Variance", "Sharpe", "Equal Weight"
    
    constraints_applied = Column(JSONB, nullable=False, default=list)

    current_allocation = Column(JSONB, nullable=False, default=dict)     # e.g., {"AAPL": 0.10, "Cash": 0.90}
    recommended_allocation = Column(JSONB, nullable=False, default=dict) # e.g., {"AAPL": 0.40, "Cash": 0.60}
    suggested_trades = Column(JSONB, nullable=False, default=list)       # e.g., [{"symbol": "AAPL", "side": "buy", "qty": 150, "target_weight": 0.40}]

    # Projected outputs
    expected_return = Column(Float, nullable=False, default=0.0)
    expected_volatility = Column(Float, nullable=False, default=0.0)
    sharpe_ratio = Column(Float, nullable=False, default=0.0)
    diversification_score = Column(Float, nullable=False, default=0.0)
    tracking_error = Column(Float, nullable=False, default=0.0)
    confidence_score = Column(Float, nullable=False, default=1.0)

    status = Column(String(30), default="pending", nullable=False)  # pending, approved, rejected, executed
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)

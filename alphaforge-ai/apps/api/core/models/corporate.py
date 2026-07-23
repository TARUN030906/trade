import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    String,
    Float,
    DateTime,
    JSON
)
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class CorporateEventSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "corporate_event_snapshots"

    event_id = Column(String(100), unique=True, index=True, nullable=False)
    company_id = Column(String(100), index=True, nullable=False)
    security_id = Column(String(100), index=True, nullable=True)
    
    event_category = Column(String(50), index=True, nullable=False)     # "EARNINGS", "CORPORATE_ACTION", "OWNERSHIP", "INSIDE_TRADE"
    event_subtype = Column(String(50), index=True, nullable=False)      # "CASH_DIVIDEND", "STOCK_SPLIT", "REVENUE_SURPRISE", "MUTUAL_FUND_CHANGE", "DIRECTOR_SALE", "BUYBACK"
    
    announcement_timestamp = Column(DateTime(timezone=True), nullable=False)
    effective_date = Column(DateTime(timezone=True), nullable=True)
    filing_id = Column(String(100), nullable=True)
    
    revision_history = Column(JSONB, nullable=False, default=list)      # [{ "revised_at": "...", "old_values": {...}, "new_values": {...} }]
    
    raw_values = Column(JSONB, nullable=False, default=dict)             # Dividend amount, stock split ratio, buyback price etc.
    estimates = Column(JSONB, nullable=False, default=dict)              # e.g., {"revenue_consensus": 10.5B, "eps_consensus": 0.45}
    actuals = Column(JSONB, nullable=False, default=dict)                # e.g., {"revenue": 11.2B, "eps": 0.48}
    surprise_metrics = Column(JSONB, nullable=False, default=dict)       # e.g., {"eps_surprise_pct": 6.6, "surprise_index": 1.5}
    
    ownership_changes = Column(JSONB, nullable=False, default=dict)      # e.g., {"promoter_pct": 52.4, "mutual_funds_pct_change": 0.8}
    insider_activity = Column(JSONB, nullable=False, default=dict)       # e.g., {"shares_traded": 15000, "trade_value": 75000}
    market_impact = Column(JSONB, nullable=False, default=dict)          # e.g., {"gap_pct": 2.1, "volatility_score": 8.5}
    
    event_status = Column(String(30), default="DECLARED")                # "DECLARED", "COMPLETED", "REVISED"
    confidence_score = Column(Float, default=1.0)
    ai_summary = Column(String(1000), nullable=True)
    data_source = Column(String(50), default="AlphaForge Corporate Analytics")
    
    last_update_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)

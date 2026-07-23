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

class CompanyIntelligenceSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "company_intelligence_snapshots"

    company_id = Column(String(50), nullable=False)
    symbol = Column(String(25), index=True, nullable=False)
    exchange = Column(String(25), default="NSE")
    sector = Column(String(100), index=True, nullable=True)
    industry = Column(String(100), nullable=True)
    
    reporting_period = Column(String(25), nullable=False)                 # e.g., "FY2026", "Q1_2026", "TTM"
    financial_statement_version = Column(String(25), default="v1.0")
    
    # Financial metrics partitions
    valuation_metrics = Column(JSONB, nullable=False, default=dict)        # PE, PEG, DCF intrinsic value, etc.
    growth_metrics = Column(JSONB, nullable=False, default=dict)           # YoY growth and CAGRs
    profitability_metrics = Column(JSONB, nullable=False, default=dict)    # ROE, ROCE, margins
    dividend_metrics = Column(JSONB, nullable=False, default=dict)         # yield, payout ratio
    
    fundamental_scores = Column(JSONB, nullable=False, default=dict)       # Piotroski F-score, Altman Z-score, combined health score
    peer_comparison_summary = Column(JSONB, nullable=False, default=dict) # peer percentiles relative to sector
    
    data_quality_score = Column(Float, default=1.0)
    last_update_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)

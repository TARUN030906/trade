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

class EconomicEventSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "economic_event_snapshots"

    event_id = Column(String(100), unique=True, index=True, nullable=False)
    event_type = Column(String(50), index=True, nullable=False)            # e.g., "GDP", "CPI", "Inflation", "PMI"
    country = Column(String(50), index=True, nullable=False)               # e.g., "United States", "India", "Japan"
    region = Column(String(50), nullable=True)                             # e.g., "North America", "Eurozone"
    
    scheduled_timestamp = Column(DateTime(timezone=True), nullable=False)
    release_timestamp = Column(DateTime(timezone=True), nullable=True)     # Actual release time
    
    previous_value = Column(Float, nullable=True)
    consensus_estimate = Column(Float, nullable=True)
    actual_value = Column(Float, nullable=True)
    
    revision_history = Column(JSONB, nullable=False, default=list)         # List of revisions, e.g. [{"revised_at": "...", "old_value": 0.5, "new_value": 0.6}]
    surprise_index = Column(Float, nullable=True)                          # Standardized Surprise score
    importance_level = Column(String(20), default="MEDIUM")                # "HIGH", "MEDIUM", "LOW"
    
    affected_asset_classes = Column(JSONB, nullable=False, default=list)   # e.g., ["Equities", "Forex", "Bonds"]
    market_impact = Column(JSONB, nullable=False, default=dict)            # e.g., {"volatility_score": 8.5, "forex_pips": 15.0}
    
    ai_summary = Column(String(1000), nullable=True)
    data_source = Column(String(50), default="AlphaForge Intelligence")
    
    last_update_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)

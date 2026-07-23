import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from sqlalchemy import String, ForeignKey, Boolean, DateTime, Text, Float
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class ResearchSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable representation of an AI Research analysis snapshot.
    Ensures explainability, reproducibility, and consistent decision support.
    """
    __tablename__ = "research_snapshots"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    asset_id: Mapped[str] = mapped_column(String(50), nullable=False) # Ticker or symbol, e.g. "AAPL", "BTC-USD"
    research_type: Mapped[str] = mapped_column(String(50), default="EQUITY") # EQUITY, OPTIONS, FUTURES, MACRO, CRYPTO, FOREX
    
    # Context versions
    market_data_version: Mapped[str] = mapped_column(String(100), default="LATEST")
    financial_statement_version: Mapped[str] = mapped_column(String(100), default="LATEST")
    
    # Processed intelligence inputs
    news_references: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    macroeconomic_context: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    technical_summary: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    alternative_data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    
    # AI Reasoning cases
    bull_case: Mapped[str] = mapped_column(Text, nullable=False)
    bear_case: Mapped[str] = mapped_column(Text, nullable=False)
    base_case: Mapped[str] = mapped_column(Text, nullable=False)
    investment_thesis: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Evidence & Citations references
    supporting_evidence: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    citations: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

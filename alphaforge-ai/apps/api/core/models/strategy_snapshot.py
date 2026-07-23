import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy import String, ForeignKey, Boolean, DateTime, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base, UUIDMixin, TimestampMixin

class StrategySnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "strategy_snapshots"

    strategy_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    asset_types: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False) # e.g. ["EQUITY", "ETF"]
    entry_rules: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False) 
    exit_rules: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    risk_rules: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    position_sizing_rules: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    
    indicators_used: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    parameters: Mapped[Dict[str, float]] = mapped_column(JSON, default=dict, nullable=False)
    
    validation_status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # PENDING, VALID, INVALID
    validation_errors: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    
    backtest_summary: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    paper_trading_summary: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    
    live_trading_compatibility: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

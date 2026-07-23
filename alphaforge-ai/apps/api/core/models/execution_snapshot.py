import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, ForeignKey, Numeric, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base, UUIDMixin, TimestampMixin

class ExecutionSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "execution_snapshots"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    strategy_id: Mapped[Optional[uuid.UUID]] = mapped_column(nullable=True)
    broker_id: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., KITE, ANGELONE, UPSTOX, IBKR, ALPACA, BINANCE
    account_id: Mapped[str] = mapped_column(String(100), nullable=False)
    order_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    
    asset_id: Mapped[str] = mapped_column(String(50), nullable=False)
    order_type: Mapped[str] = mapped_column(String(30), nullable=False)  # MARKET, LIMIT, STOP_LOSS, etc.
    quantity: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    
    risk_validation_result: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    routing_decision: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    execution_status: Mapped[str] = mapped_column(String(30), default="SUBMITTED", nullable=False)
    
    fill_details: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    commission_fees: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)
    latency_ms: Mapped[int] = mapped_column(nullable=False, default=0)
    portfolio_impact: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

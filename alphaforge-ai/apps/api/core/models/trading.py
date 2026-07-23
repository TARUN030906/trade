import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Numeric, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base, UUIDMixin, TimestampMixin

class PaperAccount(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "paper_accounts"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    balance: Mapped[float] = mapped_column(Numeric(18, 4), default=100000.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)

    orders: Mapped[List["Order"]] = relationship("Order", back_populates="account", cascade="all, delete-orphan")
    trades: Mapped[List["Trade"]] = relationship("Trade", back_populates="account", cascade="all, delete-orphan")
    positions: Mapped[List["Position"]] = relationship("Position", back_populates="account", cascade="all, delete-orphan")

class Order(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "orders"
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("paper_accounts.id", ondelete="CASCADE"), nullable=False)
    symbol: Mapped[str] = mapped_column(String(50), nullable=False)
    side: Mapped[str] = mapped_column(String(20), nullable=False) # e.g. BUY, SELL
    type: Mapped[str] = mapped_column(String(20), nullable=False) # e.g. LIMIT, MARKET
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # e.g. PENDING, FILLED, CANCELLED
    quantity: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    filled_quantity: Mapped[float] = mapped_column(Numeric(18, 6), default=0.0, nullable=False)

    account: Mapped["PaperAccount"] = relationship("PaperAccount", back_populates="orders")
    trades: Mapped[List["Trade"]] = relationship("Trade", back_populates="order", cascade="all, delete-orphan")

class Trade(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "trades"
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("paper_accounts.id", ondelete="CASCADE"), nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    symbol: Mapped[str] = mapped_column(String(50), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    commission: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    account: Mapped["PaperAccount"] = relationship("PaperAccount", back_populates="trades")
    order: Mapped["Order"] = relationship("Order", back_populates="trades")

class Position(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "positions"
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("paper_accounts.id", ondelete="CASCADE"), nullable=False)
    symbol: Mapped[str] = mapped_column(String(50), nullable=False)
    quantity: Mapped[float] = mapped_column(Numeric(18, 6), default=0.0, nullable=False)
    average_entry_price: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)
    current_price: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)

    account: Mapped["PaperAccount"] = relationship("PaperAccount", back_populates="positions")

class PortfolioSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "portfolio_snapshots"
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("paper_accounts.id", ondelete="CASCADE"), nullable=False)
    equity: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    cash: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    unrealized_pnl: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    realized_pnl: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)

class CashLedger(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "cash_ledger"
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("paper_accounts.id", ondelete="CASCADE"), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    transaction_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. DEPOSIT, WITHDRAW, REALIZED_PNL
    reference_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

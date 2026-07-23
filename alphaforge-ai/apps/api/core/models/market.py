import uuid
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base, UUIDMixin, TimestampMixin

class Exchange(Base, UUIDMixin, TimestampMixin):
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False) # e.g. NYSE, NASDAQ, NSE
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), nullable=False)

    instruments: Mapped[List["Instrument"]] = relationship("Instrument", back_populates="exchange")

class AssetClass(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "asset_classes"
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False) # e.g. EQUITY, OPTION, FEATURE, CRYPTO
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    instruments: Mapped[List["Instrument"]] = relationship("Instrument", back_populates="asset_class")

class Instrument(Base, UUIDMixin, TimestampMixin):
    symbol: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    exchange_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("exchanges.id", ondelete="CASCADE"), nullable=False)
    asset_class_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("asset_classes.id", ondelete="CASCADE"), nullable=False)
    is_tradable: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    exchange: Mapped["Exchange"] = relationship("Exchange", back_populates="instruments")
    asset_class: Mapped["AssetClass"] = relationship("AssetClass", back_populates="instruments")

class Symbol(Base, UUIDMixin, TimestampMixin):
    ticker: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    instrument_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)

    instrument: Mapped["Instrument"] = relationship("Instrument")

class Timeframe(Base, UUIDMixin, TimestampMixin):
    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False) # e.g. 1m, 5m, 1h, 1D
    minutes: Mapped[int] = mapped_column(Integer, nullable=False)

class TradingSession(Base, UUIDMixin, TimestampMixin):
    name: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. Pre-Market, Regular
    start_time: Mapped[str] = mapped_column(String(10), nullable=False) # e.g. "09:30"
    end_time: Mapped[str] = mapped_column(String(10), nullable=False) # e.g. "16:00"
    exchange_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("exchanges.id", ondelete="CASCADE"), nullable=False)

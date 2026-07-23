import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Index, BigInteger
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from database import Base

class Instrument(Base):
    """
    Instrument metadata cache representable on the database layer.
    Maps exchanges, symbols, and contract profiles.
    """
    __tablename__ = "instruments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    symbol = Column(String(50), nullable=False, index=True)
    exchange = Column(String(20), nullable=False, index=True)  # NSE, BSE, NASDAQ, etc.
    name = Column(String(100), nullable=True)
    instrument_type = Column(String(20), nullable=False)  # EQUITY, OPTION, FUTURE, INDEX
    expiry = Column(DateTime(timezone=True), nullable=True)
    strike_price = Column(Float, nullable=True)
    option_type = Column(String(5), nullable=True)  # CE, PE
    tick_size = Column(Float, nullable=False, default=0.05)
    lot_size = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, nullable=False, default=True)
    metadata_fields = Column(JSONB, nullable=True)  # Store dynamic corporate actions/details
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Establish unique index per symbol + exchange
    __table_args__ = (
        Index("uq_instrument_symbol_exchange", "symbol", "exchange", unique=True),
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "symbol": self.symbol,
            "exchange": self.exchange,
            "name": self.name,
            "instrument_type": self.instrument_type,
            "expiry": self.expiry.isoformat() if self.expiry else None,
            "strike_price": self.strike_price,
            "option_type": self.option_type,
            "tick_size": self.tick_size,
            "lot_size": self.lot_size,
            "is_active": self.is_active,
            "metadata": self.metadata_fields,
        }

class LiveTick(Base):
    """
    LiveTick schema mapping high frequency feeds.
    TimescaleDB hypertable definition (partitioned by timestamp on DB migration).
    """
    __tablename__ = "live_ticks"

    timestamp = Column(DateTime(timezone=True), primary_key=True, nullable=False)
    instrument_id = Column(UUID(as_uuid=True), ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True, nullable=False)
    last_price = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False, default=0)
    bid_price = Column(Float, nullable=True)
    bid_qty = Column(Integer, nullable=True)
    ask_price = Column(Float, nullable=True)
    ask_qty = Column(Integer, nullable=True)
    
    # Establish composite index helper
    __table_args__ = (
        Index("idx_live_ticks_instrument_time", "instrument_id", "timestamp", postgresql_using="btree"),
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "instrument_id": str(self.instrument_id),
            "last_price": self.last_price,
            "volume": self.volume,
            "bid_price": self.bid_price,
            "bid_qty": self.bid_qty,
            "ask_price": self.ask_price,
            "ask_qty": self.ask_qty,
        }

class OHLCCandle(Base):
    """
    OHLCCandle representing bucketed historical quotes.
    TimescaleDB hypertable definition (partitioned by timestamp on DB migration).
    """
    __tablename__ = "candles"

    timestamp = Column(DateTime(timezone=True), primary_key=True, nullable=False)
    instrument_id = Column(UUID(as_uuid=True), ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True, nullable=False)
    timeframe = Column(String(10), primary_key=True, nullable=False)  # 1s, 5s, 1m, 1h, etc.
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False, default=0)

    # Establish index helper
    __table_args__ = (
        Index("idx_candles_instrument_frame_time", "instrument_id", "timeframe", "timestamp", postgresql_using="btree"),
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "instrument_id": str(self.instrument_id),
            "timeframe": self.timeframe,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
        }

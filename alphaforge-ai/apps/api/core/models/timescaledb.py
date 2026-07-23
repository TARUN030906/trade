from datetime import datetime
from sqlalchemy import String, Numeric, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base

class Tick(Base):
    __tablename__ = "ticks"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    price: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    volume: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)

class OHLC(Base):
    __tablename__ = "ohlc"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    open: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    high: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    low: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    close: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    volume: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)

class OrderBookSnapshot(Base):
    __tablename__ = "order_book_snapshots"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    bids: Mapped[dict] = mapped_column(JSONB, nullable=False) # e.g. [{"price": 100.5, "quantity": 10}, ...]
    asks: Mapped[dict] = mapped_column(JSONB, nullable=False) # e.g. [{"price": 100.6, "quantity": 5}, ...]

class OptionChainSnapshot(Base):
    __tablename__ = "option_chain_snapshots"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    strike: Mapped[float] = mapped_column(Numeric(18, 4), primary_key=True)
    option_type: Mapped[str] = mapped_column(String(10), primary_key=True) # e.g. CALL, PUT
    bid: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    ask: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    implied_volatility: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)

class GreeksSnapshot(Base):
    __tablename__ = "greeks_snapshots"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    delta: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)
    gamma: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)
    theta: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)
    vega: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)
    rho: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False)

class OISnapshot(Base):
    __tablename__ = "oi_snapshots"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    symbol: Mapped[str] = mapped_column(String(50), primary_key=True)
    open_interest: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)

class NewsTimeline(Base):
    __tablename__ = "news_timeline"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    source: Mapped[str] = mapped_column(String(100), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False) # Range from -1 to 1

class MarketEvent(Base):
    __tablename__ = "market_events"
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(100), primary_key=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    impact_level: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. HIGH, MEDIUM, LOW

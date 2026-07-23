import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import String, DateTime, ForeignKey, Text, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models.base import Base, UUIDMixin, TimestampMixin

class ReplaySession(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "replay_sessions"

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    speed: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="paused", nullable=False)  # paused, playing, completed, failed
    virtual_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    additional_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)

    bookmarks: Mapped[list["ReplayBookmark"]] = relationship(
        "ReplayBookmark", back_populates="session", cascade="all, delete-orphan"
    )
    snapshots: Mapped[list["SimulationStateSnapshot"]] = relationship(
        "SimulationStateSnapshot", back_populates="session", cascade="all, delete-orphan"
    )


class ReplayBookmark(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "replay_bookmarks"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("replay_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    session: Mapped["ReplaySession"] = relationship("ReplaySession", back_populates="bookmarks")


class SimulationStateSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "simulation_state_snapshots"

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("replay_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    virtual_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    playback_speed: Mapped[float] = mapped_column(Float, nullable=False)
    
    session_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    market_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    technical_analysis_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    pattern_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    market_regime_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    news_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    portfolio_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    strategy_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    alert_state: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)

    session: Mapped["ReplaySession"] = relationship("ReplaySession", back_populates="snapshots")

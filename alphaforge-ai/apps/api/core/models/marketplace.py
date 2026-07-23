import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import String, ForeignKey, Boolean, DateTime, Text, Integer, Float, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class CreatorProfile(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "creator_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reputation_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    revenue_share_pct: Mapped[float] = mapped_column(Float, default=20.0, nullable=False) # e.g. 20% billing goes to platform, 80% to creator
    subscribers_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_assets_under_copy: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)

    strategies: Mapped[List["Strategy"]] = relationship("Strategy", back_populates="creator", cascade="all, delete-orphan")
    discussions: Mapped[List["CommunityDiscussion"]] = relationship("CommunityDiscussion", back_populates="creator", cascade="all, delete-orphan")


class Strategy(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "marketplace_strategies"

    creator_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    strategy_type: Mapped[str] = mapped_column(String(50), nullable=False) # manual, algorithmic, ai, options
    time_horizon: Mapped[str] = mapped_column(String(50), nullable=False) # intraday, swing, positional, long-term
    asset_universe: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list) # e.g., ["AAPL", "BTC/USD"]
    is_paper: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    current_version: Mapped[str] = mapped_column(String(50), default="1.0.0", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # PENDING, APPROVED, REJECTED

    creator: Mapped["CreatorProfile"] = relationship("CreatorProfile", back_populates="strategies")
    snapshots: Mapped[List["StrategyPerformanceSnapshot"]] = relationship("StrategyPerformanceSnapshot", back_populates="strategy", cascade="all, delete-orphan")
    subscriptions: Mapped[List["Subscription"]] = relationship("Subscription", back_populates="strategy", cascade="all, delete-orphan")
    reviews: Mapped[List["StrategyReview"]] = relationship("StrategyReview", back_populates="strategy", cascade="all, delete-orphan")


class StrategyPerformanceSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "strategy_performance_snapshots"

    strategy_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("marketplace_strategies.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    creator_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False)
    asset_universe: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    time_horizon: Mapped[str] = mapped_column(String(50), nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    historical_return: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    max_drawdown: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    sharpe_ratio: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    sortino_ratio: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    num_subscribers: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    assets_under_copy: Mapped[float] = mapped_column(Numeric(18, 4), default=0.0, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False) # PENDING, VERIFIED, REJECTED
    last_audit_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    performance_calculation_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    strategy: Mapped["Strategy"] = relationship("Strategy", back_populates="snapshots")


class Subscription(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "marketplace_subscriptions"

    follower_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    strategy_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("marketplace_strategies.id", ondelete="CASCADE"), nullable=False)
    capital_allocation: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False)
    risk_scale: Mapped[float] = mapped_column(Float, default=1.0, nullable=False) # scaling factor: 0.1 to 5.0
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False) # ACTIVE, PAUSED, STOPPED
    last_billing_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    next_billing_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    strategy: Mapped["Strategy"] = relationship("Strategy", back_populates="subscriptions")
    copy_config: Mapped["CopyTradingConfiguration"] = relationship("CopyTradingConfiguration", back_populates="subscription", uselist=False, cascade="all, delete-orphan")


class CopyTradingConfiguration(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "copy_trading_configurations"

    subscription_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("marketplace_subscriptions.id", ondelete="CASCADE"), unique=True, nullable=False)
    max_allocation: Mapped[float] = mapped_column(Numeric(18, 4), nullable=False) # max amount to allocate for this copy trading sub
    exposure_limits: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # e.g. {"max_position_pct": 0.2}
    stop_copy_drawdown_pct: Mapped[float] = mapped_column(Float, default=0.15, nullable=False) # automatically stop copying if drawdown > 15%
    pause_copy_pnl: Mapped[float] = mapped_column(Float, default=-1000.0, nullable=False) # pause if cumulative PnL drops below this
    performance_limit_pnl: Mapped[Optional[float]] = mapped_column(Float, nullable=True) # take profit limit
    emergency_stop: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    subscription: Mapped["Subscription"] = relationship("Subscription", back_populates="copy_config")


class CommunityDiscussion(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "community_discussions"

    creator_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("creator_profiles.id", ondelete="CASCADE"), nullable=False)
    strategy_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("marketplace_strategies.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    creator: Mapped["CreatorProfile"] = relationship("CreatorProfile", back_populates="discussions")
    comments: Mapped[List["CommunityComment"]] = relationship("CommunityComment", back_populates="discussion", cascade="all, delete-orphan")


class CommunityComment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "community_comments"

    discussion_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("community_discussions.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    discussion: Mapped["CommunityDiscussion"] = relationship("CommunityDiscussion", back_populates="comments")


class StrategyReview(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "strategy_reviews"

    strategy_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("marketplace_strategies.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, default=5, nullable=False) # 1 to 5 star rating
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    strategy: Mapped["Strategy"] = relationship("Strategy", back_populates="reviews")

    __table_args__ = (
        UniqueConstraint("strategy_id", "user_id", name="uq_strategy_user_review"),
    )

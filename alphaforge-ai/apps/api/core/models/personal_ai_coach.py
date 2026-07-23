import uuid
from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Text, Float, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class BehaviorIntelligenceSnapshot(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "behavior_intelligence_snapshots"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    analysis_period: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. DAILY, WEEKLY, MONTHLY
    trading_discipline_score: Mapped[float] = mapped_column(Float, nullable=False)
    risk_management_score: Mapped[float] = mapped_column(Float, nullable=False)
    entry_quality_score: Mapped[float] = mapped_column(Float, nullable=False)
    exit_quality_score: Mapped[float] = mapped_column(Float, nullable=False)
    position_sizing_score: Mapped[float] = mapped_column(Float, nullable=False)
    emotional_stability_score: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Store dynamic lists of configurations
    behavioral_patterns_detected: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    top_strengths: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    improvement_opportunities: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    recommended_learning_topics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    
    coaching_summary: Mapped[str] = mapped_column(Text, nullable=False)
    progress_trend: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

class TradingJournal(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "trading_journals"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    trade_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("trades.id", ondelete="SET NULL"), nullable=True)
    reason_for_entry: Mapped[str] = mapped_column(Text, nullable=False, default="")
    reason_for_exit: Mapped[str] = mapped_column(Text, nullable=False, default="")
    emotional_state: Mapped[str] = mapped_column(String(100), nullable=False, default="") # e.g. Fear, Greed, FOMO, Revenge Trading, Overconfidence, Loss Aversion, Confirmation Bias, Emotional Trading
    lessons_learned: Mapped[str] = mapped_column(Text, nullable=False, default="")
    ai_commentary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    daily_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    screenshot_url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

class ActiveHabit(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "active_habits"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    habit_name: Mapped[str] = mapped_column(String(100), nullable=False)
    frequency: Mapped[str] = mapped_column(String(50), default="DAILY", nullable=False) # DAILY, WEEKLY
    target_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    current_streak: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_completed: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False) # ACTIVE, PAUSED, COMPLETED

class BehaviorGoal(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "behavior_goals"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    goal_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False) # PROFIT, RISK, CONSISTENCY, LEARNING, HABIT
    target_value: Mapped[float] = mapped_column(Float, nullable=False)
    current_value: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    timeframe: Mapped[str] = mapped_column(String(50), default="WEEKLY", nullable=False) # DAILY, WEEKLY, MONTHLY
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False) # ACTIVE, ACHIEVED, FAILED

class CoachingSession(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "coaching_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False) # DAILY, WEEKLY, MONTHLY
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    action_items: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list) # List of dict or str
    feedback_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

class ProgressMetric(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "coach_progress_metrics"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    metric_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. discipline, risk, execution
    score: Mapped[float] = mapped_column(Float, nullable=False)

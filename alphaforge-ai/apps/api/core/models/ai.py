import uuid
from typing import List, Optional
from sqlalchemy import String, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.models.base import Base, UUIDMixin, TimestampMixin

class AIConversation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "ai_conversations"
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    messages: Mapped[List["ConversationMessage"]] = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")

class ConversationMessage(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "conversation_messages"
    conversation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. user, assistant, system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    token_usage: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True) # { prompt, completion }

    conversation: Mapped["AIConversation"] = relationship("AIConversation", back_populates="messages")

class ResearchReport(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "research_reports"
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    findings: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="DRAFT", nullable=False) # e.g. DRAFT, PUBLISHED

class DecisionHistory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "decision_history"
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    strategy_id: Mapped[Optional[uuid.UUID]] = mapped_column(String(100), nullable=True) # Reference to strategies
    action: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. BUY, SELL, HOLD
    symbol: Mapped[str] = mapped_column(String(50), nullable=False)
    confidence: Mapped[float] = mapped_column(nullable=False)
    details: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

class ModelMetadata(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "model_metadata"
    model_name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. OpenAI, Anthropic, Custom
    api_base: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    configuration: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

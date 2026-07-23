import uuid
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base, UUIDMixin, TimestampMixin

class PerformanceSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable recording of system performance, API profiling, database latency,
    caching hit statistics, and machine utilization metrics.
    """
    __tablename__ = "performance_snapshots"
    __table_args__ = {"extend_existing": True}

    environment: Mapped[str] = mapped_column(String(50), nullable=False)        # testing, staging, production
    platform_version: Mapped[str] = mapped_column(String(50), nullable=False)   # application version e.g. v2.0.0
    
    # Latency indicators (in milliseconds)
    api_latency: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # {"p50": 12.5, "p95": 45.0, "p99": 120.0}
    database_latency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ai_latency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    strategy_latency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    order_latency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    # Machine resources
    memory_used_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    cpu_used_pct: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    
    # Platform metrics
    cache_hit_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    active_websockets: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    throughput_rps: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    error_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    capacity_utilization: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    
    benchmark_version: Mapped[str] = mapped_column(String(50), nullable=False, default="v1")
    snapshot_timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id) if self.id else None,
            "environment": self.environment,
            "platform_version": self.platform_version,
            "api_latency": self.api_latency,
            "database_latency": self.database_latency,
            "ai_latency": self.ai_latency,
            "strategy_latency": self.strategy_latency,
            "order_latency": self.order_latency,
            "memory_used_pct": self.memory_used_pct,
            "cpu_used_pct": self.cpu_used_pct,
            "cache_hit_ratio": self.cache_hit_ratio,
            "active_websockets": self.active_websockets,
            "throughput_rps": self.throughput_rps,
            "error_rate": self.error_rate,
            "capacity_utilization": self.capacity_utilization,
            "benchmark_version": self.benchmark_version,
            "snapshot_timestamp": self.snapshot_timestamp.isoformat() if self.snapshot_timestamp else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class RecoveryStateSnapshot(Base, UUIDMixin):
    """
    Immutable representation of the multi-region disaster recovery and HA posture.
    """
    __tablename__ = "platform_recovery_snapshots"

    recovery_id: Mapped[uuid.UUID] = mapped_column(UUID, default=uuid.uuid4, unique=True, index=True)
    region_id: Mapped[str] = mapped_column(String(50), nullable=False, index=True) # e.g. us-east-1, eu-west-1
    environment: Mapped[str] = mapped_column(String(50), nullable=False, default="production", index=True)
    
    active_deployment: Mapped[str] = mapped_column(String(55), default="active", nullable=False) # active, standby, failing_over, offline
    replication_health: Mapped[str] = mapped_column(String(50), default="synced", nullable=False) # synced, lagging, disconnected
    backup_status: Mapped[str] = mapped_column(String(50), default="verified", nullable=False) # verified, ongoing, failed
    
    latest_recovery_point: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    recovery_objective_rto_sec: Mapped[int] = mapped_column(Integer, default=30, nullable=False) # Recovery Time Objective target
    recovery_point_objective_rpo_sec: Mapped[int] = mapped_column(Integer, default=10, nullable=False) # Recovery Point Objective target
    
    failover_state: Mapped[str] = mapped_column(String(50), default="quiescent", nullable=False) # quiescent, dry_run, executing, failedover
    service_availability: Mapped[float] = mapped_column(Float, default=100.0, nullable=False) # availability metrics percent
    data_integrity_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False) # 0.0 to 1.0 integrity check outcome
    
    active_incidents: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # associated active alert incident IDs
    recovery_progress: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # {"steps_done": 4, "total_steps": 4, "logs": [...]}
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "recovery_id": str(self.recovery_id),
            "region_id": self.region_id,
            "environment": self.environment,
            "active_deployment": self.active_deployment,
            "replication_health": self.replication_health,
            "backup_status": self.backup_status,
            "latest_recovery_point": self.latest_recovery_point.isoformat() if self.latest_recovery_point else None,
            "recovery_objective_rto_sec": self.recovery_objective_rto_sec,
            "recovery_point_objective_rpo_sec": self.recovery_point_objective_rpo_sec,
            "failover_state": self.failover_state,
            "service_availability": self.service_availability,
            "data_integrity_score": self.data_integrity_score,
            "active_incidents": self.active_incidents,
            "recovery_progress": self.recovery_progress,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class BackupJobRecord(Base, UUIDMixin, TimestampMixin):
    """
    Roster record for scheduled or ad-hoc database backups and objects snapshots.
    """
    __tablename__ = "platform_backup_records"

    backup_type: Mapped[str] = mapped_column(String(50), default="incremental", nullable=False) # full, incremental, pitr
    status: Mapped[str] = mapped_column(String(50), default="successful", nullable=False) # successful, running, failed, verified
    
    storage_path: Mapped[str] = mapped_column(String(255), nullable=False)
    checksum_sha256: Mapped[str] = mapped_column(String(100), nullable=False)
    
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    verification_outcome: Mapped[str] = mapped_column(String(1000), default="Integrity checks passed", nullable=False)
    verified_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "backup_type": self.backup_type,
            "status": self.status,
            "storage_path": self.storage_path,
            "checksum_sha256": self.checksum_sha256,
            "size_bytes": self.size_bytes,
            "verification_outcome": self.verification_outcome,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None
        }


class ChaosExperimentRecord(Base, UUIDMixin, TimestampMixin):
    """
    Tracks executed disaster simulations drills (latency injection, cluster node crashes).
    """
    __tablename__ = "platform_chaos_experiments"

    experiment_name: Mapped[str] = mapped_column(String(100), nullable=False)
    failure_target: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. secondary_db_replica, cache_cluster_node_2
    
    failure_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. latency_injection, failover_trigger, partition
    duration_sec: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    
    status: Mapped[str] = mapped_column(String(50), default="completed", nullable=False) # initiated, executing, completed, aborted
    blast_radius_remediated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    logs: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # steps execution trace: [{"time": "...", "msg": "..."}]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "experiment_name": self.experiment_name,
            "failure_target": self.failure_target,
            "failure_type": self.failure_type,
            "duration_sec": self.duration_sec,
            "status": self.status,
            "blast_radius_remediated": self.blast_radius_remediated,
            "logs": self.logs,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None
        }

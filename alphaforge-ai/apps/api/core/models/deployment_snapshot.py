import uuid
from typing import Dict, Any, Optional
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base, UUIDMixin, TimestampMixin

class DeploymentSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Immutable representation of a deployment event, environment state,
    and container health snapshot. Allows auditable trace of deployments,
    strategies and rollback chains.
    """
    __tablename__ = "deployment_snapshots"
    __table_args__ = {"extend_existing": True}

    environment: Mapped[str] = mapped_column(String(50), nullable=False)  # local, testing, staging, production
    version: Mapped[str] = mapped_column(String(50), nullable=False)      # application version e.g. v1.1.0
    git_commit: Mapped[str] = mapped_column(String(100), nullable=False)  # git SHA hash
    docker_tag: Mapped[str] = mapped_column(String(150), nullable=False)  # docker image registry tag
    migration_version: Mapped[str] = mapped_column(String(100), nullable=False)  # database migration schema version
    config_version: Mapped[str] = mapped_column(String(50), nullable=False)      # configuration revision version
    strategy: Mapped[str] = mapped_column(String(50), nullable=False)      # ROLLING, BLUE_GREEN, CANARY
    status: Mapped[str] = mapped_column(String(50), nullable=False)        # STARTED, IN_PROGRESS, COMPLETED, FAILED, ROLLED_BACK
    
    # Complex metadata payloads
    health_result: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict) # endpoints check outcomes, latency, memory, CPU
    
    # Rollback and backup link metrics
    rollback_ref: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True) # UUID of reverted deployment
    backup_ref: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)               # DB / S3 backup tag reference
    
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0) # duration of deploy process in millis
    triggered_by: Mapped[str] = mapped_column(String(100), nullable=False)       # user, CI/CD, agent ID triggering deployment

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "environment": self.environment,
            "version": self.version,
            "git_commit": self.git_commit,
            "docker_tag": self.docker_tag,
            "migration_version": self.migration_version,
            "config_version": self.config_version,
            "strategy": self.strategy,
            "status": self.status,
            "health_result": self.health_result,
            "rollback_ref": str(self.rollback_ref) if self.rollback_ref else None,
            "backup_ref": self.backup_ref,
            "duration_ms": self.duration_ms,
            "triggered_by": self.triggered_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

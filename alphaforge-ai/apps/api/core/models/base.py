from datetime import datetime
import uuid
from sqlalchemy import DateTime, Integer, String, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, declared_attr

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    
    @declared_attr.directive
    def __tablename__(cls) -> str:
        # Autogenerate table name from class name, e.g. UserTimeline -> user_timeline
        import re
        name = cls.__name__
        pattern = re.compile(r'(?<!^)(?=[A-Z])')
        # Pluralize simple names by appending 's' or handle custom rules
        transformed_name = pattern.sub('_', name).lower()
        if transformed_name.endswith('y'):
            return transformed_name[:-1] + "ies"
        elif transformed_name.endswith('s') or transformed_name.endswith('x') or transformed_name.endswith('sh') or transformed_name.endswith('ch'):
            return transformed_name + "es"
        else:
            return transformed_name + "s"

class UUIDMixin:
    """Mixin to add UUID primary key automatically."""
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

class TimestampMixin:
    """Mixin to add created_at and updated_at datetime columns."""
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

class SoftDeleteMixin:
    """Mixin to support soft deletion flags."""
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

class AuditMixin:
    """Mixin to log creator and modifier identifiers."""
    created_by: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    updated_by: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

class VersionMixin:
    """Mixin to support optimistic concurrency locking."""
    version: Mapped[int] = mapped_column(
        Integer,
        default=1,
        onupdate=lambda ctx: ctx.current_parameters['version'] + 1 if 'version' in ctx.current_parameters else 1,
        nullable=False
    )

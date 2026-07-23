import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class APIKey(Base, UUIDMixin, TimestampMixin):
    """
    API Keys generated for third-party developer integrations.
    """
    __tablename__ = "platform_api_keys"

    key_hash: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    key_prefix: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True) # organizational scope API keys
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Entitlement configurations for the API Key
    scopes: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # e.g. ["read:market", "write:orders"]
    rate_limits: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"rpm": 120, "rpd": 10000}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "key_prefix": self.key_prefix,
            "name": self.name,
            "user_id": str(self.user_id) if self.user_id else None,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "is_active": self.is_active,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "scopes": self.scopes,
            "rate_limits": self.rate_limits,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None,
            "updated_at": self.updated_at.isoformat() if hasattr(self, "updated_at") and self.updated_at else None,
        }


class ServiceAccount(Base, UUIDMixin, TimestampMixin):
    """
    Service Account credentials for non-human workspace machine-to-machine agents.
    """
    __tablename__ = "platform_service_accounts"

    client_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    client_secret_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    scopes: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "client_id": self.client_id,
            "name": self.name,
            "description": self.description,
            "organization_id": str(self.organization_id),
            "is_active": self.is_active,
            "scopes": self.scopes,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None,
        }


class APIRequestLog(Base, UUIDMixin):
    """
    Immutable representation of APIRequestSnapshot logs for auditing, billing, security, and metrics logging.
    """
    __tablename__ = "platform_api_request_logs"

    request_id: Mapped[uuid.UUID] = mapped_column(UUID, default=uuid.uuid4, unique=True, index=True)
    correlation_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    api_version: Mapped[str] = mapped_column(String(20), nullable=False, default="v1")
    client_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. "web", "mobile", "sdk", "partner"
    
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    service_account_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, nullable=True)
    
    auth_method: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. "oauth2", "jwt", "api_key", "service_account"
    granted_scopes: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    
    endpoint: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    request_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # query params, client IPs
    
    response_status: Mapped[int] = mapped_column(Integer, nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    rate_limit_state: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False) # e.g. {"remaining": 99, "limit": 100}
    
    trace_id: Mapped[str] = mapped_column(String(100), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "request_id": str(self.request_id),
            "correlation_id": self.correlation_id,
            "api_version": self.api_version,
            "client_type": self.client_type,
            "user_id": str(self.user_id) if self.user_id else None,
            "service_account_id": str(self.service_account_id) if self.service_account_id else None,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "auth_method": self.auth_method,
            "granted_scopes": self.granted_scopes,
            "endpoint": self.endpoint,
            "request_metadata": self.request_metadata,
            "response_status": self.response_status,
            "latency_ms": self.latency_ms,
            "rate_limit_state": self.rate_limit_state,
            "trace_id": self.trace_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class WebhookSubscription(Base, UUIDMixin, TimestampMixin):
    """
    Subscribed webhook channels registered by enterprise team developers.
    """
    __tablename__ = "platform_webhook_subscriptions"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(UUID, nullable=False)
    
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    target_url: Mapped[str] = mapped_column(String(500), nullable=False)
    secret_token: Mapped[str] = mapped_column(String(100), nullable=False) # token to sign webhook payloads
    
    events: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False) # e.g. ["order.filled", "price.alert"]
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "organization_id": str(self.organization_id),
            "name": self.name,
            "target_url": self.target_url,
            "events": self.events,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if hasattr(self, "created_at") and self.created_at else None,
        }


class WebhookDeliveryLog(Base, UUIDMixin):
    """
    Detailed logs tracking delivery attempts for webhook event execution.
    """
    __tablename__ = "platform_webhook_delivery_logs"

    subscription_id: Mapped[uuid.UUID] = mapped_column(UUID, ForeignKey("platform_webhook_subscriptions.id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    delivery_status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False) # e.g. "success", "failed", "retrying", "dlq"
    attempt_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    last_response_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    last_response_body: Mapped[Optional[str] ] = mapped_column(String, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "subscription_id": str(self.subscription_id),
            "event_type": self.event_type,
            "payload": self.payload,
            "delivery_status": self.delivery_status,
            "attempt_count": self.attempt_count,
            "last_response_code": self.last_response_code,
            "last_response_body": self.last_response_body,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

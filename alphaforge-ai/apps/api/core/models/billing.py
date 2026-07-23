import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from sqlalchemy import String, ForeignKey, Integer, DateTime, Boolean, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB, UUID

from core.models.base import Base, UUIDMixin, TimestampMixin

class PlatformPlan(Base, UUIDMixin, TimestampMixin):
    """
    Subscribed plans (Free, Individual, Professional, Team, Enterprise, Educational, Custom Tiers).
    """
    __tablename__ = "platform_plans"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    pricing: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    features: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    quotas: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "name": self.name,
            "code": self.code,
            "pricing": self.pricing,
            "features": self.features,
            "quotas": self.quotas,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else datetime.utcnow().isoformat()
        }


class BillingSubscription(Base, UUIDMixin, TimestampMixin):
    """
    Client subscriptions tracking Stripe statuses (Monthly, Quarterly, Annual, Trial, Paused, Cancelled, Expired).
    """
    __tablename__ = "platform_subscriptions"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    plan_code: Mapped[str] = mapped_column(String(50), ForeignKey("platform_plans.code"), nullable=False, index=True)
    
    status: Mapped[str] = mapped_column(String(50), default="trial", nullable=False, index=True)
    current_period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    current_period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    stripe_subscription_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    stripe_customer_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    trial_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    trial_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "plan_code": self.plan_code,
            "status": self.status,
            "current_period_start": self.current_period_start.isoformat() if self.current_period_start else None,
            "current_period_end": self.current_period_end.isoformat() if self.current_period_end else None,
            "cancel_at_period_end": self.cancel_at_period_end,
            "stripe_subscription_id": self.stripe_subscription_id,
            "stripe_customer_id": self.stripe_customer_id,
            "trial_start": self.trial_start.isoformat() if self.trial_start else None,
            "trial_end": self.trial_end.isoformat() if self.trial_end else None,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else datetime.utcnow().isoformat()
        }


class PlatformLicense(Base, UUIDMixin, TimestampMixin):
    """
    License records associated with a subscription (Single User, Multi User, Seat Based, concurrent details).
    """
    __tablename__ = "platform_licenses"

    subscription_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("platform_subscriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    license_type: Mapped[str] = mapped_column(String(50), nullable=False)  # single_user, seat_based, concurrent, etc.
    max_seats: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    license_key: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "subscription_id": str(self.subscription_id),
            "license_type": self.license_type,
            "max_seats": self.max_seats,
            "is_active": self.is_active,
            "license_key": self.license_key,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class PlatformSeatAllocation(Base, UUIDMixin, TimestampMixin):
    """
    Seat allocations maps individual users to a Seat-Based or Multi-User PlatformLicense.
    """
    __tablename__ = "platform_seat_allocations"

    license_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("platform_licenses.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    allocated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "license_id": str(self.license_id),
            "user_id": str(self.user_id),
            "allocated_at": self.allocated_at.isoformat() if self.allocated_at else datetime.utcnow().isoformat()
        }


class UsageMeter(Base, UUIDMixin, TimestampMixin):
    """
    Tracks incremental platform consumption (API Calls, Storage, AI Requests, Workflows, Backtests, etc.).
    """
    __tablename__ = "platform_usage_meters"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # api_calls, storage, ai_requests, etc.
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "entity_type": self.entity_type,
            "quantity": self.quantity,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else datetime.utcnow().isoformat()
        }


class Invoice(Base, UUIDMixin, TimestampMixin):
    """
    Invoice records for subscription billing, pricing lists, and credit statements.
    """
    __tablename__ = "platform_invoices"

    subscription_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("platform_subscriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    invoice_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="unpaid", nullable=False, index=True)  # paid, unpaid, refunded, void
    payment_method: Mapped[str] = mapped_column(String(50), nullable=True)
    billing_details: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    pdf_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "subscription_id": str(self.subscription_id),
            "invoice_number": self.invoice_number,
            "amount": self.amount,
            "currency": self.currency,
            "status": self.status,
            "payment_method": self.payment_method,
            "billing_details": self.billing_details,
            "pdf_url": self.pdf_url,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class PaymentTransition(Base, UUIDMixin, TimestampMixin):
    """
    History log of transactional payments and states (Card, UPI, netbanking, wallet, refund actions).
    """
    __tablename__ = "platform_payments"

    invoice_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("platform_invoices.id", ondelete="SET NULL"), nullable=True, index=True)
    payment_gateway_ref: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    method: Mapped[str] = mapped_column(String(50), nullable=False)  # card, upi, netbanking, wallet
    status: Mapped[str] = mapped_column(String(50), default="succeeded", nullable=False, index=True)  # succeeded, failed, pending, refunded

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "invoice_id": str(self.invoice_id) if self.invoice_id else None,
            "payment_gateway_ref": self.payment_gateway_ref,
            "amount": self.amount,
            "currency": self.currency,
            "method": self.method,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class Coupon(Base, UUIDMixin, TimestampMixin):
    """
    Promotional discounts, trials, upgrade codes, and referral balances.
    """
    __tablename__ = "platform_coupons"

    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    discount_type: Mapped[str] = mapped_column(String(50), nullable=False)  # percentage, fixed_amount
    value: Mapped[float] = mapped_column(Float, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "code": self.code,
            "discount_type": self.discount_type,
            "value": self.value,
            "active": self.active,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else datetime.utcnow().isoformat()
        }


class EntitlementSnapshot(Base, UUIDMixin, TimestampMixin):
    """
    Aggregated entitlement status containing license scopes, current usage quotas, and seat limits.
    Authorized features evaluate against this snapshot.
    """
    __tablename__ = "platform_entitlement_snapshots"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    subscription_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("platform_subscriptions.id", ondelete="SET NULL"), nullable=True, index=True)
    
    active_plan: Mapped[str] = mapped_column(String(50), default="free", nullable=False)
    license_type: Mapped[str] = mapped_column(String(50), default="single_user", nullable=False)
    seat_allocation: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    
    enabled_features: Mapped[dict] = mapped_column(JSONB, default=list, nullable=False)
    usage_quotas: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    current_usage: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    
    billing_status: Mapped[str] = mapped_column(String(50), default="unknown", nullable=False)
    trial_status: Mapped[str] = mapped_column(String(50), default="not_trialing", nullable=False)
    expiration_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_payment_status: Mapped[str] = mapped_column(String(50), default="unknown", nullable=False)
    
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "subscription_id": str(self.subscription_id) if self.subscription_id else None,
            "active_plan": self.active_plan,
            "license_type": self.license_type,
            "seat_allocation": self.seat_allocation,
            "enabled_features": self.enabled_features,
            "usage_quotas": self.usage_quotas,
            "current_usage": self.current_usage,
            "billing_status": self.billing_status,
            "trial_status": self.trial_status,
            "expiration_date": self.expiration_date.isoformat() if self.expiration_date else None,
            "last_payment_status": self.last_payment_status,
            "timestamp": self.timestamp.isoformat() if self.timestamp else datetime.utcnow().isoformat()
        }

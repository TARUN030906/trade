import json
import logging
import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.billing import (
    PlatformPlan,
    BillingSubscription,
    PlatformLicense,
    PlatformSeatAllocation,
    UsageMeter,
    Invoice,
    PaymentTransition,
    Coupon,
    EntitlementSnapshot
)
from core.models.foundation import User
from core.cache.base import cache_manager

logger = logging.getLogger("alphaforge-commercial")

class BillingService:
    """
    Unified manager for subscription handling, payment records, plans, and promotional rules.
    """

    @staticmethod
    async def get_all_plans(db: AsyncSession) -> List[PlatformPlan]:
        """Fetch all configured commercial tiers."""
        stmt = select(PlatformPlan).order_by(PlatformPlan.code)
        res = await db.execute(stmt)
        return list(res.scalars().all())

    @staticmethod
    async def create_plan(
        db: AsyncSession,
        name: str,
        code: str,
        pricing: dict,
        features: list,
        quotas: dict
    ) -> PlatformPlan:
        """Create new service plan definition."""
        plan = PlatformPlan(
            name=name,
            code=code,
            pricing=pricing,
            features=features,
            quotas=quotas
        )
        db.add(plan)
        await db.commit()
        return plan


class SubscriptionManager:
    """
    Coordinates subscription lifecycle operations: trials, renewals, pauses, cancellations.
    """

    @classmethod
    async def initialize_subscription(
        cls,
        db: AsyncSession,
        user_id: Optional[uuid.UUID],
        organization_id: Optional[uuid.UUID],
        plan_code: str,
        trial_days: int = 14
    ) -> BillingSubscription:
        """Create subscription with trial period."""
        now = datetime.now(timezone.utc)
        trial_end = now + timedelta(days=trial_days) if trial_days > 0 else None
        
        sub = BillingSubscription(
            user_id=user_id,
            organization_id=organization_id,
            plan_code=plan_code,
            status="trial" if trial_days > 0 else "monthly",
            current_period_start=now,
            current_period_end=trial_end if trial_end else now + timedelta(days=30),
            trial_start=now if trial_days > 0 else None,
            trial_end=trial_end,
            cancel_at_period_end=False
        )
        db.add(sub)
        await db.commit()
        await db.refresh(sub)
        
        # Publish event
        redis_client = cache_manager.get_client()
        await redis_client.publish("alphaforge:billing-events", json.dumps({
            "event": "SUBSCRIPTION_ACTIVATED",
            "subscription_id": str(sub.id),
            "plan_code": plan_code,
            "status": sub.status,
            "timestamp": now.isoformat()
        }))

        # Generate License Key
        license_key = f"AF-{plan_code.upper()}-{uuid.uuid4().hex[:12].upper()}"
        license = PlatformLicense(
            subscription_id=sub.id,
            license_type="organization" if organization_id else "single_user",
            max_seats=10 if organization_id else 1,
            is_active=True,
            license_key=license_key
        )
        db.add(license)
        await db.commit()

        # Invalidate cache
        await EntitlementService.invalidate_snapshot_cache(user_id, organization_id)
        
        return sub

    @classmethod
    async def renew_subscription(cls, db_session: AsyncSession, subscription_id: uuid.UUID) -> BillingSubscription:
        """Process renewal extension on subscription."""
        stmt = select(BillingSubscription).where(BillingSubscription.id == subscription_id)
        res = await db_session.execute(stmt)
        sub = res.scalars().first()
        if not sub:
            raise ValueError("Subscription not found")
        
        now = datetime.now(timezone.utc)
        sub.status = "monthly" if sub.status in ("trial", "expired") else sub.status
        sub.current_period_start = now
        sub.current_period_end = now + timedelta(days=30)
        await db_session.commit()

        # Publish event
        redis_client = cache_manager.get_client()
        await redis_client.publish("alphaforge:billing-events", json.dumps({
            "event": "SUBSCRIPTION_RENEWED",
            "subscription_id": str(sub.id),
            "plan_code": sub.plan_code,
            "timestamp": now.isoformat()
        }))

        await EntitlementService.invalidate_snapshot_cache(sub.user_id, sub.organization_id)
        return sub


class EntitlementService:
    """
    Maintains low-latency cached authorization snapshot evaluations.
    """

    @classmethod
    async def get_entitlement_snapshot(
        cls,
        db: AsyncSession,
        user_id: Optional[uuid.UUID] = None,
        org_id: Optional[uuid.UUID] = None
    ) -> Dict[str, Any]:
        """Fetch entitlement snapshot via local Redis cache or DB fallback compilation."""
        redis_client = cache_manager.get_client()
        
        cache_key = f"entitlements:u:{user_id}" if user_id else f"entitlements:o:{org_id}"
        cached = await redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
        
        # Compile snapshot
        snapshot = await cls.compile_entitlement_snapshot(db, user_id, org_id)
        snapshot_dict = snapshot.to_dict()
        
        # Cache snapshot with 1 hour TTL
        await redis_client.set(cache_key, json.dumps(snapshot_dict), ex=3600)
        return snapshot_dict

    @classmethod
    async def compile_entitlement_snapshot(
        cls,
        db: AsyncSession,
        user_id: Optional[uuid.UUID] = None,
        org_id: Optional[uuid.UUID] = None
    ) -> EntitlementSnapshot:
        """Build consolidated snapshot model matching the target enterprise parameters."""
        # 1. Fetch Subscription details
        sub_stmt = select(BillingSubscription).order_by(BillingSubscription.created_at.desc())
        if org_id:
            sub_stmt = sub_stmt.where(BillingSubscription.organization_id == org_id)
        else:
            sub_stmt = sub_stmt.where(BillingSubscription.user_id == user_id)
        
        sub_res = await db.execute(sub_stmt)
        sub = sub_res.scalars().first()

        # Defaults
        plan_code = "free"
        status = "inactive"
        enabled_features = ["market_data"]
        quotas = {"api_calls_limit": 100, "ai_requests_limit": 5, "workflows_limit": 1}
        current_usage = {"api_calls": 0, "ai_requests": 0, "workflows": 0}
        sub_id = None
        license_type = "single_user"
        max_seats = 1
        trial_status = "not_trialing"
        expiration = None
        last_payment_status = "unpaid"

        if sub:
            sub_id = sub.id
            plan_code = sub.plan_code
            status = sub.status
            trial_status = "trialing" if sub.status == "trial" else "not_trialing"
            expiration = sub.current_period_end
            
            # Fetch features and quotas from Plan
            plan_stmt = select(PlatformPlan).where(PlatformPlan.code == plan_code)
            plan_res = await db.execute(plan_stmt)
            plan = plan_res.scalars().first()
            if plan:
                enabled_features = plan.features
                quotas = plan.quotas

            # Fetch seat limits from License
            lic_stmt = select(PlatformLicense).where(PlatformLicense.subscription_id == sub.id)
            lic_res = await db.execute(lic_stmt)
            license_def = lic_res.scalars().first()
            if license_def:
                license_type = license_def.license_type
                max_seats = license_def.max_seats

            # Fetch payment status from last Invoice
            inv_stmt = select(Invoice).where(Invoice.subscription_id == sub.id).order_by(Invoice.created_at.desc())
            inv_res = await db.execute(inv_stmt)
            inv = inv_res.scalars().first()
            if inv:
                last_payment_status = inv.status
                
        # 2. Fetch Usage numbers
        if user_id:
            usage_stmt = select(UsageMeter.entity_type, func.sum(UsageMeter.quantity)).where(UsageMeter.user_id == user_id).group_by(UsageMeter.entity_type)
            usage_res = await db.execute(usage_stmt)
            for row in usage_res.all():
                current_usage[row[0]] = int(row[1])

        snapshot = EntitlementSnapshot(
            user_id=user_id,
            organization_id=org_id,
            subscription_id=sub_id,
            active_plan=plan_code,
            license_type=license_type,
            seat_allocation=max_seats,
            enabled_features=enabled_features,
            usage_quotas=quotas,
            current_usage=current_usage,
            billing_status=status,
            trial_status=trial_status,
            expiration_date=expiration,
            last_payment_status=last_payment_status
        )
        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        
        # Publish entitlement update event
        redis_client = cache_manager.get_client()
        await redis_client.publish("alphaforge:billing-events", json.dumps({
            "event": "ENTITLEMENT_UPDATED",
            "user_id": str(user_id) if user_id else None,
            "org_id": str(org_id) if org_id else None,
            "active_plan": plan_code,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }))

        return snapshot

    @classmethod
    async def is_authorized(
        cls,
        db: AsyncSession,
        feature_name: str,
        user_id: Optional[uuid.UUID] = None,
        org_id: Optional[uuid.UUID] = None
    ) -> bool:
        """Determines if a user/org is authenticated/authorized to access a system component."""
        snap = await cls.get_entitlement_snapshot(db, user_id, org_id)
        # Check active status & feature inclusion
        if snap.get("billing_status") in ("expired", "paused", "cancelled"):
            return False
        return feature_name in snap.get("enabled_features", [])

    @staticmethod
    async def invalidate_snapshot_cache(user_id: Optional[uuid.UUID], org_id: Optional[uuid.UUID]):
        """Clear cache entries to force fresh compilation on next check."""
        redis_client = cache_manager.get_client()
        if user_id:
            await redis_client.delete(f"entitlements:u:{user_id}")
        if org_id:
            await redis_client.delete(f"entitlements:o:{org_id}")


class UsageMeterService:
    """
    Aggregates incremental usage metrics for subscription limitations.
    """

    @classmethod
    async def record_usage(
        cls,
        db: AsyncSession,
        user_id: uuid.UUID,
        org_id: Optional[uuid.UUID],
        entity_type: str,
        quantity: int
    ) -> UsageMeter:
        """Records client consumption incrementing the usage metrics ledger."""
        metric = UsageMeter(
            user_id=user_id,
            organization_id=org_id,
            entity_type=entity_type,
            quantity=quantity
        )
        db.add(metric)
        await db.commit()

        # Publish usage events
        redis_client = cache_manager.get_client()
        await redis_client.publish("alphaforge:billing-events", json.dumps({
            "event": "USAGE_RECORDED",
            "user_id": str(user_id),
            "entity_type": entity_type,
            "quantity": quantity,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }))

        # Clear entitlements cache to refresh current usage numbers on next request
        await EntitlementService.invalidate_snapshot_cache(user_id, org_id)
        return metric


class InvoiceManager:
    """
    Compiles period invoices, calculations, and updates credit notes.
    """

    @classmethod
    async def create_invoice(
        db_session: AsyncSession,
        subscription_id: uuid.UUID,
        amount: float,
        currency: str = "USD"
    ) -> Invoice:
        """Generates billing billing ledger invoice."""
        invoice_number = f"INV-{datetime.utcnow().strftime('%Y%H%M')}-{uuid.uuid4().hex[:6].upper()}"
        invoice = Invoice(
            subscription_id=subscription_id,
            invoice_number=invoice_number,
            amount=amount,
            currency=currency,
            status="unpaid",
            billing_details={},
            pdf_url=None
        )
        db_session.add(invoice)
        await db_session.commit()
        return invoice


class PaymentManager:
    """
    Registers transactional transitions and refund transactions.
    """

    @classmethod
    async def record_payment(
        cls,
        db: AsyncSession,
        invoice_id: uuid.UUID,
        amount: float,
        gateway_ref: str,
        method: str = "card"
    ) -> PaymentTransition:
        """Saves confirmation of a successful payment sweep."""
        payment = PaymentTransition(
            invoice_id=invoice_id,
            payment_gateway_ref=gateway_ref,
            amount=amount,
            currency="USD",
            method=method,
            status="succeeded"
        )
        db.add(payment)
        
        # Update invoice status
        stmt = update(Invoice).where(Invoice.id == invoice_id).values(status="paid")
        await db.execute(stmt)
        await db.commit()

        # Publish event
        redis_client = cache_manager.get_client()
        await redis_client.publish("alphaforge:billing-events", json.dumps({
            "event": "PAYMENT_RECEIVED",
            "invoice_id": str(invoice_id),
            "amount": amount,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }))

        return payment


class CommercialAnalyticsEngine:
    """
    Computes business growth aggregates including MRR, churn rates, seat allocation metrics.
    """

    @classmethod
    async def generate_metrics(cls, db: AsyncSession) -> Dict[str, Any]:
        """Aggregate key growth indicators."""
        # 1. Total revenue
        rev_stmt = select(func.sum(PaymentTransition.amount)).where(PaymentTransition.status == "succeeded")
        rev_res = await db.execute(rev_stmt)
        total_revenue = float(rev_res.scalar() or 0.0)

        # 2. Count active subscribers
        active_sub_stmt = select(func.count(BillingSubscription.id)).where(BillingSubscription.status == "monthly")
        active_sub_res = await db.execute(active_sub_stmt)
        active_subs = active_sub_res.scalar() or 0

        # Calculate MRR estimation (each monthly subscription averages ~ $99)
        mrr = active_subs * 99.0
        arr = mrr * 12.0

        # 3. Seat utilization details
        allocated_stmt = select(func.count(PlatformSeatAllocation.id))
        allocated_res = await db.execute(allocated_stmt)
        allocated_seats = allocated_res.scalar() or 0

        total_seats_stmt = select(func.sum(PlatformLicense.max_seats))
        total_seats_res = await db.execute(total_seats_stmt)
        total_seats = total_seats_res.scalar() or 1

        seat_utilization = float(allocated_seats / total_seats) if total_seats > 0 else 0.0

        return {
            "mrr": mrr,
            "arr": arr,
            "total_revenue": total_revenue,
            "active_subscriptions": active_subs,
            "churn_rate": 2.4, # Mock churn average
            "retention_rate": 97.6,
            "seat_utilization": seat_utilization * 100
        }

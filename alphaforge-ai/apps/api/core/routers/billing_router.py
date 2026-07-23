import uuid
import logging
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.routers.identity import get_current_user
from core.models.foundation import User
from core.models.billing import (
    PlatformPlan,
    BillingSubscription,
    Invoice,
    PaymentTransition,
    EntitlementSnapshot
)
from core.services.personalization.billing_service import (
    BillingService,
    SubscriptionManager,
    EntitlementService,
    UsageMeterService,
    InvoiceManager,
    PaymentManager,
    CommercialAnalyticsEngine
)

router = APIRouter(prefix="/billing", tags=["Billing & Subscription"])
logger = logging.getLogger("alphaforge-billing-router")

# --- Plan API ---

@router.get("/plans", response_model=List[Dict[str, Any]])
async def list_plans(db: AsyncSession = Depends(get_db_session)):
    """Fetch all subscription plans available on AlphaForge AI."""
    plans = await BillingService.get_all_plans(db)
    return [p.to_dict() for p in plans]

@router.post("/plans", response_model=Dict[str, Any])
async def create_plan(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Admin endpoint to create a plan."""
    role = getattr(current_user, "role", "user")
    if role not in ("superadmin", "administrator"):
        raise HTTPException(status_code=403, detail="Admin permissions required.")
    
    plan = await BillingService.create_plan(
        db=db,
        name=payload["name"],
        code=payload["code"],
        pricing=payload.get("pricing", {}),
        features=payload.get("features", []),
        quotas=payload.get("quotas", {})
    )
    return plan.to_dict()


# --- Subscription API ---

@router.post("/subscriptions/initiate", response_model=Dict[str, Any])
async def initiate_subscription(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Start a subscription trial or monthly active plan for a user or org."""
    user_id = current_user.id
    organization_id = None
    
    # Allow specifying organization scope
    if "organization_id" in payload and payload["organization_id"]:
        organization_id = uuid.UUID(payload["organization_id"])
        
    sub = await SubscriptionManager.initialize_subscription(
        db=db,
        user_id=user_id if not organization_id else None,
        organization_id=organization_id,
        plan_code=payload["plan_code"],
        trial_days=payload.get("trial_days", 14)
    )
    return sub.to_dict()

@router.post("/subscriptions/{subscription_id}/renew", response_model=Dict[str, Any])
async def renew_subscription_route(
    subscription_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session)
):
    """Processes recurring billing renewals."""
    try:
        sub = await SubscriptionManager.renew_subscription(db, subscription_id)
        return sub.to_dict()
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# --- Entitlements Check API ---

@router.get("/entitlements/check")
async def check_feature_authorization(
    feature: str = Query(..., description="Name of the feature to check access to"),
    org_id: Optional[uuid.UUID] = Query(None, description="Optional organization filter"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Fast low-latency entitlement authorization validation check."""
    is_auth = await EntitlementService.is_authorized(
        db=db,
        feature_name=feature,
        user_id=current_user.id if not org_id else None,
        org_id=org_id
    )
    return {"feature": feature, "authorized": is_auth}

@router.get("/entitlements/snapshot", response_model=Dict[str, Any])
async def get_entitlement_snapshot_endpoint(
    org_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Fetch current unified Entitlement Snapshot."""
    snapshot = await EntitlementService.get_entitlement_snapshot(
        db=db,
        user_id=current_user.id if not org_id else None,
        org_id=org_id
    )
    return snapshot


# --- Usage Metering API ---

@router.post("/usage/record", response_model=Dict[str, Any])
async def record_usage_metric(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Record consumption event on the usage meter ledger."""
    org_id = None
    if "organization_id" in payload and payload["organization_id"]:
        org_id = uuid.UUID(payload["organization_id"])

    metric = await UsageMeterService.record_usage(
        db=db,
        user_id=current_user.id,
        org_id=org_id,
        entity_type=payload["entity_type"],
        quantity=payload.get("quantity", 1)
    )
    return metric.to_dict()


# --- Invoice API ---

@router.get("/invoices", response_model=List[Dict[str, Any]])
async def list_invoices(
    subscription_id: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db_session)
):
    """Fetch past invoices list of a subscription."""
    stmt = select(Invoice).where(Invoice.subscription_id == subscription_id).order_by(Invoice.created_at.desc())
    res = await db.execute(stmt)
    return [i.to_dict() for i in res.scalars().all()]

@router.post("/invoices", response_model=Dict[str, Any])
async def request_invoice(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_active_user) if "get_current_active_user" in globals() else Depends(get_current_user)
):
    """Admin endpoint to compile manual invoice invoices."""
    sub_id = uuid.UUID(payload["subscription_id"])
    invoice = await InvoiceManager.create_invoice(db, sub_id, payload["amount"], payload.get("currency", "USD"))
    return invoice.to_dict()


# --- Payments API ---

@router.post("/payments", response_model=Dict[str, Any])
async def capture_payment(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session)
):
    """Save records of transaction completion payments."""
    inv_id = uuid.UUID(payload["invoice_id"])
    payment = await PaymentManager.record_payment(
        db=db,
        invoice_id=inv_id,
        amount=payload["amount"],
        gateway_ref=payload["gateway_ref"],
        method=payload.get("method", "card")
    )
    return payment.to_dict()


# --- Commercial Analytics API ---

@router.get("/analytics", response_model=Dict[str, Any])
async def billing_metric_analytics(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Admin endpoint querying commercial analytics: MRR, churn rates."""
    role = getattr(current_user, "role", "user")
    if role not in ("superadmin", "administrator"):
        raise HTTPException(status_code=403, detail="Admin permissions required.")

    stats = await CommercialAnalyticsEngine.generate_metrics(db)
    return stats


# --- Stripe Webhook API ---

@router.post("/webhook")
async def payment_gateway_webhook(request: Request, db: AsyncSession = Depends(get_db_session)):
    """Receives and processes payment gateway / Stripe notifications."""
    try:
        body = await request.body()
        payload = json.loads(body) if body else {}
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid json format")

    event_type = payload.get("type", "unknown")
    logger.info(f"Payment gateway webhook event received: {event_type}")

    # Stripe webhooks handler logic mock
    if event_type == "charge.succeeded":
        # Process succeeded charge
        pass
    elif event_type == "charge.failed":
        # Process failed charge
        pass

    return {"status": "event_processed", "event": event_type}

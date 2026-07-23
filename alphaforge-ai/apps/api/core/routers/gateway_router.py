import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.routers.identity import get_current_user
from core.models.foundation import User
from core.models.gateway import APIKey, ServiceAccount, APIRequestLog, WebhookSubscription, WebhookDeliveryLog
from core.services.personalization.gateway_service import APIKeyManager, WebhookDispatcher

router = APIRouter(prefix="/gateway", tags=["API Gateway & Integrations"])

# --- API Keys Endpoints ---

@router.get("/keys", response_model=List[Dict[str, Any]])
async def list_api_keys(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """List active API Keys associated with the current user."""
    stmt = select(APIKey).where(APIKey.user_id == current_user.id)
    res = await db.execute(stmt)
    keys = res.scalars().all()
    return [k.to_dict() for k in keys]

@router.post("/keys", response_model=Dict[str, Any])
async def create_api_key(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Create a new developer API Key."""
    scopes = payload.get("scopes", ["read:market"])
    rate_limits = payload.get("rate_limits", {"rpm": 60, "rpd": 5000})
    expires_in_days = payload.get("expires_in_days", 30)
    
    key_record, raw_key = await APIKeyManager.generate_key(
        db=db,
        name=payload["name"],
        user_id=current_user.id,
        organization_id=payload.get("organization_id"),
        scopes=scopes,
        rate_limits=rate_limits,
        expires_in_days=expires_in_days
    )
    # Output the raw_key token ONLY ONCE during key creation!
    data = key_record.to_dict()
    data["raw_key"] = raw_key
    return data

@router.delete("/keys/{key_id}")
async def revoke_api_key(
    key_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Revoke an active API Key."""
    stmt = select(APIKey).where(APIKey.id == key_id, APIKey.user_id == current_user.id)
    res = await db.execute(stmt)
    key_rec = res.scalars().first()
    
    if not key_rec:
        raise HTTPException(status_code=404, detail="API Key not found")
        
    key_rec.is_active = False
    db.add(key_rec)
    await db.commit()
    return {"status": "revoked", "id": str(key_id)}


# --- Webhooks Endpoints ---

@router.get("/webhooks", response_model=List[Dict[str, Any]])
async def list_webhook_subscriptions(
    org_id: uuid.UUID = Query(..., description="Organization scope for webhook registry"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Fetch webhook subscriptions for an organization."""
    stmt = select(WebhookSubscription).where(WebhookSubscription.organization_id == org_id)
    res = await db.execute(stmt)
    subs = res.scalars().all()
    return [s.to_dict() for s in subs]

@router.post("/webhooks", response_model=Dict[str, Any])
async def subscribe_webhook(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Create a new Webhook Subscription."""
    org_id = uuid.UUID(payload["organization_id"])
    secret_token = f"whsec_{uuid.uuid4().hex[:20]}"
    
    sub = WebhookSubscription(
        user_id=current_user.id,
        organization_id=org_id,
        name=payload["name"],
        target_url=payload["target_url"],
        secret_token=secret_token,
        events=payload.get("events", ["order.filled"]),
        is_active=True
    )
    db.add(sub)
    await db.commit()
    return sub.to_dict()

@router.post("/webhooks/{subscription_id}/test")
async def trigger_webhook_test(
    subscription_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session)
):
    """Submits a mock webhook event to test subscription URL delivery & signatures."""
    stmt = select(WebhookSubscription).where(WebhookSubscription.id == subscription_id)
    res = await db.execute(stmt)
    sub = res.scalars().first()
    
    if not sub:
        raise HTTPException(status_code=404, detail="Webhook subscription not found")
        
    mock_payload = {
        "event": "test.ping",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "AlphaForge Developer Portal webhook integration connection verification check successful."
    }
    
    delivery_log = WebhookDeliveryLog(
        id=uuid.uuid4(),
        subscription_id=sub.id,
        event_type="test.ping",
        payload=mock_payload,
        delivery_status="pending",
        attempt_count=0
    )
    db.add(delivery_log)
    await db.flush()
    
    await WebhookDispatcher.deliver_webhook(
        db=db,
        log_id=delivery_log.id,
        target_url=sub.target_url,
        secret_token=sub.secret_token,
        event_type="test.ping",
        payload=mock_payload
    )
    await db.commit()
    
    # Reload delivery status details
    stmt_log = select(WebhookDeliveryLog).where(WebhookDeliveryLog.id == delivery_log.id)
    res_log = await db.execute(stmt_log)
    final_log = res_log.scalars().first()
    return final_log.to_dict()


# --- Analytics Endpoints ---

@router.get("/analytics", response_model=Dict[str, Any])
async def gateway_telemetry_analytics(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Aggregate volume, latency distributions, and limits status."""
    stmt_stats = select(
        func.count(APIRequestLog.id).label("total_reqs"),
        func.avg(APIRequestLog.latency_ms).label("avg_latency"),
        func.count(APIRequestLog.id).filter(APIRequestLog.response_status == 429).label("total_throttled")
    )
    res_stats = await db.execute(stmt_stats)
    stats_row = res_stats.first()
    
    total_reqs = stats_row[0] if stats_row and stats_row[0] else 0
    avg_latency = float(stats_row[1]) if stats_row and stats_row[1] else 0.0
    total_throttled = stats_row[2] if stats_row and stats_row[2] else 0

    return {
        "total_requests": total_reqs,
        "average_latency_ms": round(avg_latency, 2),
        "total_requests_throttled": total_throttled,
        "active_gateway_connections": 18
    }

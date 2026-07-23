import uuid
import hashlib
import hmac
import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Optional, Tuple
import httpx
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.gateway import APIKey, ServiceAccount, APIRequestLog, WebhookSubscription, WebhookDeliveryLog
from core.cache.base import cache_manager

logger = logging.getLogger("alphaforge-gateway-service")

class APIKeyManager:
    """
    Manages self-service API key provisioning, rotations, and verification.
    """
    
    @staticmethod
    def _hash_key(key: str) -> str:
        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    @classmethod
    async def generate_key(
        cls,
        db: AsyncSession,
        name: str,
        user_id: Optional[uuid.UUID] = None,
        organization_id: Optional[uuid.UUID] = None,
        scopes: List[str] = None,
        rate_limits: Dict[str, int] = None,
        expires_in_days: Optional[int] = 30
    ) -> Tuple[APIKey, str]:
        """
        Creates a secure API key with prefix and stores its hashed version in the database.
        Returns the database entity and the raw unhashed key token.
        """
        raw_uuid = uuid.uuid4().hex
        prefix = f"af_{raw_uuid[:8]}"
        secret = raw_uuid[8:]
        raw_key = f"{prefix}.{secret}"
        
        hashed = cls._hash_key(raw_key)
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days) if expires_in_days else None
        
        api_key = APIKey(
            key_hash=hashed,
            key_prefix=prefix,
            name=name,
            user_id=user_id,
            organization_id=organization_id,
            scopes=scopes or ["read:market"],
            rate_limits=rate_limits or {"rpm": 60, "rpd": 5000},
            expires_at=expires_at,
            is_active=True
        )
        db.add(api_key)
        await db.flush()
        return api_key, raw_key

    @classmethod
    async def resolve_and_verify_key(cls, db: AsyncSession, raw_key: str) -> Optional[APIKey]:
        """
        Verifies key authenticity by prefix extract, hash comparison, and activity validity.
        """
        if not raw_key or "." not in raw_key:
            return None
        
        prefix = raw_key.split(".")[0]
        hashed = cls._hash_key(raw_key)
        
        stmt = select(APIKey).where(
            APIKey.key_prefix == prefix,
            APIKey.key_hash == hashed,
            APIKey.is_active == True
        )
        res = await db.execute(stmt)
        key_record = res.scalars().first()
        
        if not key_record:
            return None
            
        if key_record.expires_at and key_record.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
            # Deactivate expired keys
            key_record.is_active = False
            db.add(key_record)
            await db.flush()
            return None
            
        return key_record


class ServiceAccountManager:
    """
    Manages machine-to-machine client identification credentials.
    """
    
    @staticmethod
    def _hash_secret(secret: str) -> str:
        return hashlib.sha256(secret.encode("utf-8")).hexdigest()

    @classmethod
    async def create_service_account(
        cls,
        db: AsyncSession,
        name: str,
        organization_id: uuid.UUID,
        scopes: List[str] = None,
        description: Optional[str] = None
    ) -> Tuple[ServiceAccount, str]:
        """
        Scaffolds a new client service account.
        """
        client_id = f"client_{uuid.uuid4().hex[:16]}"
        raw_secret = f"secret_{uuid.uuid4().hex[:32]}"
        hashed_secret = cls._hash_secret(raw_secret)
        
        sa = ServiceAccount(
            client_id=client_id,
            client_secret_hash=hashed_secret,
            name=name,
            description=description,
            organization_id=organization_id,
            scopes=scopes or ["read:market", "write:workspaces"],
            is_active=True
        )
        db.add(sa)
        await db.flush()
        return sa, raw_secret

    @classmethod
    async def authenticate_service_account(
        cls,
        db: AsyncSession,
        client_id: str,
        client_secret: str
    ) -> Optional[ServiceAccount]:
        """
        Validates client service account identification.
        """
        hashed = cls._hash_secret(client_secret)
        stmt = select(ServiceAccount).where(
            ServiceAccount.client_id == client_id,
            ServiceAccount.client_secret_hash == hashed,
            ServiceAccount.is_active == True
        )
        res = await db.execute(stmt)
        return res.scalars().first()


class GatewayCacheService:
    """
    Handles endpoint response caching in Redis.
    """
    
    @staticmethod
    async def get_cached_response(key_name: str) -> Optional[Dict[str, Any]]:
        try:
            client = await cache_manager.get_client()
            val = await client.get(f"cache:gw:{key_name}")
            if val:
                return json.loads(val)
        except Exception as e:
            logger.error(f"Redis cache retrieve failure: {e}")
        return None

    @staticmethod
    async def set_cached_response(key_name: str, data: Dict[str, Any], expire_seconds: int = 60) -> None:
        try:
            client = await cache_manager.get_client()
            await client.set(f"cache:gw:{key_name}", json.dumps(data), ex=expire_seconds)
        except Exception as e:
            logger.error(f"Redis cache storage failure: {e}")


class RateLimiterService:
    """
    Implements a sliding-window rate limiter in Redis.
    """

    @staticmethod
    async def check_rate_limit(
        identifier: str,
        limit_rpm: int = 60,
        window_seconds: int = 60
    ) -> Tuple[bool, int, int]:
        """
        Verifies if requests fall below thresholds within rolling windows.
        Returns Tuple (is_allowed, remaining_quota, total_limit).
        """
        try:
            client = await cache_manager.get_client()
            key = f"rate:gw:{identifier}"
            now = datetime.now(timezone.utc).timestamp()
            clear_before = now - window_seconds
            
            # Redis transaction pipeline
            pipeline = client.pipeline()
            pipeline.zremrangebyscore(key, 0, clear_before)
            pipeline.zadd(key, {str(now): now})
            pipeline.zcard(key)
            pipeline.expire(key, window_seconds + 5)
            
            res = await pipeline.execute()
            current_requests = res[2]
            
            is_allowed = current_requests <= limit_rpm
            remaining = max(0, limit_rpm - current_requests)
            return is_allowed, remaining, limit_rpm
            
        except Exception as e:
            logger.critical(f"Rate Limiter sliding-window check errored: {e}")
            # Fault tolerance: bypass limit issues silently in case of Redis breakdown
            return True, limit_rpm, limit_rpm


class WebhookDispatcher:
    """
    Dispatches webhooks to external URLs, handles retries, and dead-letter classification logs.
    """

    @classmethod
    async def dispatch_event(
        cls,
        db: AsyncSession,
        organization_id: uuid.UUID,
        event_type: str,
        payload: Dict[str, Any]
    ) -> int:
        """
        Selects active target webhook subscriptions and logs initial execution queues.
        """
        stmt = select(WebhookSubscription).where(
            WebhookSubscription.organization_id == organization_id,
            WebhookSubscription.is_active == True
        )
        res = await db.execute(stmt)
        subs = res.scalars().all()
        
        dispatch_count = 0
        for sub in subs:
            if event_type in sub.events or "*" in sub.events:
                # Add delivery queue record
                log = WebhookDeliveryLog(
                    id=uuid.uuid4(),
                    subscription_id=sub.id,
                    event_type=event_type,
                    payload=payload,
                    delivery_status="pending",
                    attempt_count=0
                )
                db.add(log)
                await db.flush()
                
                # Asynchronously trigger dispatch task
                await cls.deliver_webhook(db, log.id, sub.target_url, sub.secret_token, event_type, payload)
                dispatch_count += 1
                
        return dispatch_count

    @classmethod
    async def deliver_webhook(
        cls,
        db: AsyncSession,
        log_id: uuid.UUID,
        target_url: str,
        secret_token: str,
        event_type: str,
        payload: Dict[str, Any]
    ) -> None:
        """
        Signs the payload and performs POST requests to the developer end-point.
        """
        stmt = select(WebhookDeliveryLog).where(WebhookDeliveryLog.id == log_id)
        res = await db.execute(stmt)
        log = res.scalars().first()
        if not log:
            return
            
        log.attempt_count += 1
        log.updated_at = datetime.now(timezone.utc)
        
        # Build payload signature: HMAC hex digested signature
        body_bytes = json.dumps(payload, sort_keys=True).encode("utf-8")
        signature = hmac.new(secret_token.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-AlphaForge-Signature": signature,
            "X-AlphaForge-Event": event_type,
            "X-AlphaForge-Delivery": str(log_id)
        }
        
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(target_url, content=body_bytes, headers=headers)
                log.last_response_code = response.status_code
                log.last_response_body = response.text[:1000]
                
                if 200 <= response.status_code < 300:
                    log.delivery_status = "success"
                else:
                    if log.attempt_count >= 3:
                        log.delivery_status = "dlq" # Send to Dead Letter Queue
                    else:
                        log.delivery_status = "retrying"
        except Exception as e:
            log.last_response_code = 500
            log.last_response_body = f"Connection error: {str(e)}"
            if log.attempt_count >= 3:
                log.delivery_status = "dlq"
            else:
                log.delivery_status = "retrying"
                
        db.add(log)
        await db.flush()

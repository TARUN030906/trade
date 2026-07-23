"""
Sessions router — handle multi-device sessions list, trusted devices and revocations.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.services.session_service import SessionService
from core.schemas.identity import SessionResponseSchema

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.get("", response_model=List[SessionResponseSchema])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    session_service = SessionService(db, redis_client)
    sessions = await session_service.list_active_sessions(current_user.id)
    
    # Map to schema prefix
    return [
        {
            "id": s.id,
            "token_prefix": s.token[:12] + "...",
            "expires_at": s.expires_at,
            "device_name": s.device_name,
            "ip_address": s.ip_address,
            "user_agent": s.user_agent,
            "is_trusted": s.is_trusted,
            "last_active_at": s.last_active_at,
        }
        for s in sessions
    ]


@router.delete("/{session_id}")
async def revoke_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    session_service = SessionService(db, redis_client)
    await session_service.revoke_session_by_id(session_id, current_user.id)
    await db.commit()
    return {"message": "Session successfully revoked"}


@router.delete("")
async def revoke_all_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    session_service = SessionService(db, redis_client)
    # Revoke everything except current session if possible. For simplicity, we implement revoke all.
    count = await session_service.revoke_all_sessions(current_user.id)
    await db.commit()
    return {"message": f"Successfully revoked {count} active sessions"}


@router.put("/{session_id}/trust", response_model=SessionResponseSchema)
async def trust_device(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    session_service = SessionService(db, redis_client)
    sess = await session_service.trust_device(session_id, current_user.id)
    await db.commit()
    
    return {
        "id": sess.id,
        "token_prefix": sess.token[:12] + "...",
        "expires_at": sess.expires_at,
        "device_name": sess.device_name,
        "ip_address": sess.ip_address,
        "user_agent": sess.user_agent,
        "is_trusted": sess.is_trusted,
        "last_active_at": sess.last_active_at,
    }

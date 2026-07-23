"""
SessionService — multi-device session management, refresh token rotation, Redis-backed.
"""
import hashlib
import secrets
import uuid
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, List

import redis.asyncio as aioredis
from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from core.models.foundation import Session, RefreshToken, User

logger = logging.getLogger(__name__)

SESSION_PREFIX = "session:"
REFRESH_PREFIX = "refresh:"


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class SessionService:
    def __init__(self, db: AsyncSession, redis: aioredis.Redis):
        self.db = db
        self.redis = redis

    # ------------------------------------------------------------------
    # Create Session
    # ------------------------------------------------------------------

    async def create_session(
        self,
        user_id: uuid.UUID,
        access_token: str,
        remember_me: bool = False,
        device_info: Optional[Dict[str, Any]] = None,
    ) -> tuple[Session, str]:
        """Create DB session + refresh token. Returns (session, plain_refresh_token)."""
        info = device_info or {}

        access_ttl_days = settings.ACCESS_TOKEN_EXPIRE_MINUTES // (60 * 24) + 1
        if remember_me:
            refresh_ttl_days = settings.REMEMBER_ME_REFRESH_EXPIRE_DAYS
        else:
            refresh_ttl_days = settings.REFRESH_TOKEN_EXPIRE_DAYS

        now = datetime.now(timezone.utc)
        session = Session(
            user_id=user_id,
            token=access_token,
            expires_at=now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            is_revoked=False,
            device_name=info.get("device_name"),
            ip_address=info.get("ip_address"),
            user_agent=info.get("user_agent"),
            last_active_at=now,
        )
        self.db.add(session)
        await self.db.flush()

        # Refresh token (stored as hash, return plain to client once)
        plain_refresh = secrets.token_urlsafe(48)
        hashed_refresh = _hash_token(plain_refresh)
        refresh = RefreshToken(
            user_id=user_id,
            token_hash=hashed_refresh,
            expires_at=now + timedelta(days=refresh_ttl_days),
            device_name=info.get("device_name"),
            ip_address=info.get("ip_address"),
        )
        self.db.add(refresh)
        await self.db.flush()

        # Cache in Redis
        await self.redis.setex(
            f"{SESSION_PREFIX}{access_token}",
            settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            str(user_id),
        )

        return session, plain_refresh

    # ------------------------------------------------------------------
    # Validate & Touch Session
    # ------------------------------------------------------------------

    async def get_user_id_from_token(self, token: str) -> Optional[uuid.UUID]:
        """Check Redis first, then DB."""
        cached = await self.redis.get(f"{SESSION_PREFIX}{token}")
        if cached:
            return uuid.UUID(cached.decode())

        res = await self.db.execute(
            select(Session).where(Session.token == token, Session.is_revoked == False)
        )
        sess = res.scalars().first()
        if not sess or sess.expires_at < datetime.now(timezone.utc):
            return None

        # Re-warm cache
        remaining = int((sess.expires_at - datetime.now(timezone.utc)).total_seconds())
        if remaining > 0:
            await self.redis.setex(f"{SESSION_PREFIX}{token}", remaining, str(sess.user_id))

        return sess.user_id

    # ------------------------------------------------------------------
    # Refresh Token Rotation
    # ------------------------------------------------------------------

    async def rotate_refresh_token(self, plain_refresh_token: str) -> tuple[str, str]:
        """Exchange old refresh token for new access + refresh tokens."""
        token_hash = _hash_token(plain_refresh_token)

        res = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.is_revoked == False,
            )
        )
        rt = res.scalars().first()

        if not rt or rt.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Refresh token invalid or expired")

        # Load user
        user_res = await self.db.execute(select(User).where(User.id == rt.user_id))
        user = user_res.scalars().first()
        if not user or not user.is_active or user.is_deleted:
            raise HTTPException(status_code=401, detail="User account inactive")

        # Revoke old refresh token
        rt.is_revoked = True
        await self.db.flush()

        # Create new access + refresh tokens
        from core.security import create_access_token
        new_access = create_access_token({"sub": str(user.id)})
        new_session, new_refresh = await self.create_session(
            user_id=user.id,
            access_token=new_access,
            device_info={"ip_address": rt.ip_address, "device_name": rt.device_name},
        )

        return new_access, new_refresh

    # ------------------------------------------------------------------
    # Revoke
    # ------------------------------------------------------------------

    async def revoke_session(self, token: str) -> None:
        await self.redis.delete(f"{SESSION_PREFIX}{token}")
        await self.db.execute(
            update(Session).where(Session.token == token).values(is_revoked=True)
        )
        await self.db.flush()

    async def revoke_all_sessions(self, user_id: uuid.UUID) -> int:
        """Revoke all user sessions and refresh tokens. Returns count revoked."""
        res = await self.db.execute(
            select(Session).where(Session.user_id == user_id, Session.is_revoked == False)
        )
        sessions = res.scalars().all()
        count = 0
        for sess in sessions:
            sess.is_revoked = True
            await self.redis.delete(f"{SESSION_PREFIX}{sess.token}")
            count += 1

        await self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.is_revoked == False)
            .values(is_revoked=True)
        )
        await self.db.flush()
        logger.info(f"Revoked {count} sessions for user {user_id}")
        return count

    async def revoke_session_by_id(self, session_id: uuid.UUID, user_id: uuid.UUID) -> None:
        res = await self.db.execute(
            select(Session).where(Session.id == session_id, Session.user_id == user_id)
        )
        sess = res.scalars().first()
        if not sess:
            raise HTTPException(status_code=404, detail="Session not found")
        sess.is_revoked = True
        await self.redis.delete(f"{SESSION_PREFIX}{sess.token}")
        await self.db.flush()

    # ------------------------------------------------------------------
    # List & Trust
    # ------------------------------------------------------------------

    async def list_active_sessions(self, user_id: uuid.UUID) -> List[Session]:
        res = await self.db.execute(
            select(Session).where(Session.user_id == user_id, Session.is_revoked == False)
            .order_by(Session.created_at.desc())
        )
        return res.scalars().all()

    async def trust_device(self, session_id: uuid.UUID, user_id: uuid.UUID) -> Session:
        res = await self.db.execute(
            select(Session).where(Session.id == session_id, Session.user_id == user_id)
        )
        sess = res.scalars().first()
        if not sess:
            raise HTTPException(status_code=404, detail="Session not found")
        sess.is_trusted = True
        await self.db.flush()
        return sess

"""
AuthService — compatibility layer wrapping IdentityService and SessionService.
"""
import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from core.models.foundation import User, Session, Role
from core.services.identity_service import IdentityService
from core.services.session_service import SessionService
from core.security import verify_password


class AuthService:
    def __init__(self, session: AsyncSession, redis_client: Optional[aioredis.Redis] = None):
        self.session = session
        self.identity_service = IdentityService(session)
        self.session_service = SessionService(session, redis_client) if redis_client else None

    async def register_user(self, username: str, email: str, password: str) -> User:
        user = await self.identity_service.register_user(
            username=username,
            email=email,
            password=password,
        )
        return user

    async def authenticate_user(self, email_or_username: str, password: str) -> User:
        stmt = select(User).where(
            (User.email == email_or_username) | (User.username == email_or_username)
        )
        res = await self.session.execute(stmt)
        user = res.scalars().first()

        from fastapi import HTTPException, status
        if not user or user.is_deleted:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

        if not verify_password(user.hashed_password or "", password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        # Reset failed login count
        if user.failed_login_attempts > 0:
            user.failed_login_attempts = 0
            user.locked_until = None
            await self.session.flush()

        return user

    async def create_user_session(self, user_id: uuid.UUID, access_token: str) -> Session:
        if self.session_service:
            session_inst, _ = await self.session_service.create_session(user_id, access_token)
            return session_inst
        
        # Fallback if no redis
        from datetime import datetime, timezone, timedelta
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        session_instance = Session(
            user_id=user_id,
            token=access_token,
            expires_at=expires_at,
            is_revoked=False
        )
        self.session.add(session_instance)
        await self.session.flush()
        return session_instance

    async def revoke_session(self, token: str) -> None:
        if self.session_service:
            await self.session_service.revoke_session(token)
        else:
            from sqlalchemy import update
            await self.session.execute(
                update(Session).where(Session.token == token).values(is_revoked=True)
            )
            await self.session.flush()

    async def process_oauth_login(self, provider: str, provider_id: str, email: str, username: str) -> User:
        # Compatibility redirect to OAuth service in future
        stmt = select(User).where(User.email == email)
        res = await self.session.execute(stmt)
        user = res.scalars().first()

        if not user:
            # Auto-register using identity service
            import uuid as uuid_lib
            random_pw = str(uuid_lib.uuid4())
            user = await self.register_user(username=username, email=email, password=random_pw)
        return user

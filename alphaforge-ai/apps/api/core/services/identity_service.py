"""
IdentityService — registration, email verification, password reset, account deactivation.
"""
import secrets
import uuid
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from config import settings
from core.models.foundation import (
    User, Organization, Workspace, WorkspaceMember,
    Role, UserPreferences, NotificationPreferences,
)
from core.security import hash_password
from core.utils.email import send_email

logger = logging.getLogger(__name__)


class IdentityService:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _get_or_create_role(self, name: str, is_system: bool = True) -> Role:
        stmt = select(Role).where(Role.name == name)
        res = await self.session.execute(stmt)
        role = res.scalars().first()
        if not role:
            role = Role(name=name, description=f"System {name} role", is_system=is_system)
            self.session.add(role)
            await self.session.flush()
        return role

    async def _check_email_taken(self, email: str) -> None:
        res = await self.session.execute(select(User).where(User.email == email))
        if res.scalars().first():
            raise HTTPException(status_code=400, detail="Email is already registered")

    async def _check_username_taken(self, username: str) -> None:
        res = await self.session.execute(select(User).where(User.username == username))
        if res.scalars().first():
            raise HTTPException(status_code=400, detail="Username is already taken")

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    async def register_user(
        self,
        username: str,
        email: str,
        password: str,
        display_name: Optional[str] = None,
    ) -> User:
        await self._check_email_taken(email)
        await self._check_username_taken(username)

        verification_token = secrets.token_urlsafe(32)
        verification_expires = datetime.now(timezone.utc) + timedelta(
            hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS
        )

        hashed = hash_password(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed,
            display_name=display_name or username,
            is_active=True,
            is_email_verified=False,
            email_verification_token=verification_token,
            email_verification_expires=verification_expires,
        )
        self.session.add(user)
        await self.session.flush()

        # Seed default preferences
        prefs = UserPreferences(user_id=user.id, theme="dark", timezone="Asia/Kolkata", language="en")
        notif_prefs = NotificationPreferences(user_id=user.id)
        self.session.add(prefs)
        self.session.add(notif_prefs)

        # Auto-create personal organization + default workspace
        owner_role = await self._get_or_create_role("owner")
        org = Organization(
            name=f"{username}'s Organization",
            slug=f"{username}-{str(user.id)[:8]}",
            owner_id=user.id,
        )
        self.session.add(org)
        await self.session.flush()

        workspace = Workspace(
            name="Default Workspace",
            description="My primary trading workspace",
            organization_id=org.id,
        )
        self.session.add(workspace)
        await self.session.flush()

        member = WorkspaceMember(
            workspace_id=workspace.id,
            user_id=user.id,
            role_id=owner_role.id,
        )
        self.session.add(member)
        await self.session.flush()

        # Send verification email (fire-and-forget)
        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
        await send_email(
            to=email,
            subject="Verify your AlphaForge AI account",
            body=(
                f"Hi {display_name or username},\n\n"
                f"Please verify your email: {verify_url}\n\n"
                f"This link expires in {settings.EMAIL_VERIFICATION_EXPIRE_HOURS} hours."
            ),
        )

        logger.info(f"User registered: {email}")
        return user

    # ------------------------------------------------------------------
    # Email Verification
    # ------------------------------------------------------------------

    async def verify_email(self, token: str) -> User:
        res = await self.session.execute(
            select(User).where(User.email_verification_token == token)
        )
        user = res.scalars().first()
        if not user:
            raise HTTPException(status_code=400, detail="Invalid verification token")
        if user.is_email_verified:
            return user  # Already verified — idempotent
        if user.email_verification_expires and user.email_verification_expires < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Verification token has expired")

        user.is_email_verified = True
        user.email_verification_token = None
        user.email_verification_expires = None
        await self.session.flush()
        logger.info(f"Email verified for user: {user.email}")
        return user

    async def resend_verification_email(self, email: str) -> None:
        res = await self.session.execute(select(User).where(User.email == email))
        user = res.scalars().first()
        if not user or user.is_email_verified:
            return  # Silently succeed for security

        token = secrets.token_urlsafe(32)
        user.email_verification_token = token
        user.email_verification_expires = datetime.now(timezone.utc) + timedelta(
            hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS
        )
        await self.session.flush()

        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
        await send_email(
            to=email,
            subject="Verify your AlphaForge AI account",
            body=f"New verification link: {verify_url}",
        )

    # ------------------------------------------------------------------
    # Password Reset
    # ------------------------------------------------------------------

    async def request_password_reset(self, email: str) -> None:
        res = await self.session.execute(select(User).where(User.email == email))
        user = res.scalars().first()
        if not user or user.is_deleted:
            return  # Silently succeed — don't disclose email existence

        token = secrets.token_urlsafe(32)
        user.password_reset_token = token
        user.password_reset_expires = datetime.now(timezone.utc) + timedelta(
            hours=settings.PASSWORD_RESET_EXPIRE_HOURS
        )
        await self.session.flush()

        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        await send_email(
            to=email,
            subject="Reset your AlphaForge AI password",
            body=(
                f"Hi {user.display_name or user.username},\n\n"
                f"Reset your password here: {reset_url}\n\n"
                f"This link expires in {settings.PASSWORD_RESET_EXPIRE_HOURS} hours.\n"
                "If you didn't request this, ignore this email."
            ),
        )

    async def reset_password(self, token: str, new_password: str) -> User:
        res = await self.session.execute(
            select(User).where(User.password_reset_token == token)
        )
        user = res.scalars().first()
        if not user:
            raise HTTPException(status_code=400, detail="Invalid or expired reset token")
        if user.password_reset_expires and user.password_reset_expires < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Reset token has expired")

        user.hashed_password = hash_password(new_password)
        user.password_reset_token = None
        user.password_reset_expires = None
        user.failed_login_attempts = 0
        user.locked_until = None
        await self.session.flush()
        logger.info(f"Password reset for user: {user.email}")
        return user

    # ------------------------------------------------------------------
    # Password Change (authenticated)
    # ------------------------------------------------------------------

    async def change_password(self, user: User, old_password: str, new_password: str) -> None:
        from core.security import verify_password
        if not verify_password(user.hashed_password or "", old_password):
            raise HTTPException(status_code=400, detail="Current password is incorrect")
        user.hashed_password = hash_password(new_password)
        await self.session.flush()

    # ------------------------------------------------------------------
    # Account Deactivation
    # ------------------------------------------------------------------

    async def deactivate_account(self, user_id: uuid.UUID) -> None:
        res = await self.session.execute(select(User).where(User.id == user_id))
        user = res.scalars().first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.is_active = False
        user.is_deleted = True
        user.deleted_at = datetime.now(timezone.utc)
        await self.session.flush()
        logger.info(f"Account deactivated: {user.email}")

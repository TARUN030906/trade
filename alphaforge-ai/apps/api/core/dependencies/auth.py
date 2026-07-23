"""
Common dependencies for Authentication and Authorization RBAC checks.
"""
import uuid
from typing import Optional, List, Callable
from fastapi import Depends, HTTPException, status, Header, Cookie
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import redis.asyncio as aioredis
from redis_client import get_redis_client
from database import get_db_session
from core.models.foundation import User, Session
from core.services.session_service import SessionService
from core.services.permission_service import PermissionService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
) -> User:
    # Resolve token from Authorization header or cookie
    token_str = token
    if not token_str and authorization and authorization.startswith("Bearer "):
        token_str = authorization.split(" ")[1]

    if not token_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials not provided",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify session via SessionService
    session_service = SessionService(db, redis_client)
    user_id = await session_service.get_user_id_from_token(token_str)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has expired or been revoked",
        )

    # Load active user
    res = await db.execute(select(User).where(User.id == user_id))
    user = res.scalars().first()
    if not user or user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or deactivated",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )
    
    # Store dynamic access token in user runtime model for logout convenience
    user.current_token = token_str
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email address must be verified to perform this action",
        )
    return current_user


# ------------------------------------------------------------------
# RBAC Workspace & Org permission checks
# ------------------------------------------------------------------

class WorkspacePermissionChecker:
    def __init__(self, permission: str):
        self.permission = permission

    async def __call__(
        self,
        workspace_id: uuid.UUID,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db_session),
        redis_client: aioredis.Redis = Depends(get_redis_client),
    ) -> User:
        perm_service = PermissionService(db, redis_client)
        has_perm = await perm_service.has_workspace_permission(
            current_user.id, workspace_id, self.permission
        )
        if not has_perm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission '{self.permission}' in this workspace",
            )
        return current_user


class OrganizationPermissionChecker:
    def __init__(self, permission: str):
        self.permission = permission

    async def __call__(
        self,
        org_id: uuid.UUID,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db_session),
        redis_client: aioredis.Redis = Depends(get_redis_client),
    ) -> User:
        perm_service = PermissionService(db, redis_client)
        has_perm = await perm_service.has_organization_permission(
            current_user.id, org_id, self.permission
        )
        if not has_perm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission '{self.permission}' in this organization",
            )
        return current_user


def require_workspace_permission(permission: str):
    """Enforces workspace-level resource permissions."""
    return WorkspacePermissionChecker(permission)


def require_org_permission(permission: str):
    """Enforces organization-level resource permissions."""
    return OrganizationPermissionChecker(permission)

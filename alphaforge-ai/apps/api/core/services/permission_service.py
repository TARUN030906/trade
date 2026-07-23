"""
PermissionService — RBAC controls, permission resolution, Redis-backed caching.
"""
import uuid
import logging
import json
from typing import List, Set, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from core.models.foundation import WorkspaceMember, OrganizationMember, Role, Permission, RolePermission

logger = logging.getLogger(__name__)

USER_PERMS_CACHE_KEY = "user_perms:{user_id}:{scope_type}:{scope_id}"
CACHE_TTL = 300  # 5 minutes cache


class PermissionService:
    def __init__(self, db: AsyncSession, redis: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis

    async def get_user_workspace_permissions(self, user_id: uuid.UUID, workspace_id: uuid.UUID) -> Set[str]:
        """Resolves permissions for a user in a workspace (cached via Redis)."""
        cache_key = USER_PERMS_CACHE_KEY.format(
            user_id=str(user_id), scope_type="workspace", scope_id=str(workspace_id)
        )

        if self.redis:
            try:
                cached = await self.redis.get(cache_key)
                if cached:
                    return set(json.loads(cached.decode()))
            except Exception as e:
                logger.warning(f"Failed to read permissions from cache: {e}")

        # Resolve from DB
        stmt = (
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(Role, Role.id == RolePermission.role_id)
            .join(WorkspaceMember, WorkspaceMember.role_id == Role.id)
            .where(
                WorkspaceMember.user_id == user_id,
                WorkspaceMember.workspace_id == workspace_id,
            )
        )
        res = await self.db.execute(stmt)
        perms = set(res.scalars().all())

        # If owner/admin, also check if they are organization owner
        # Resolve org owner role just in case
        org_stmt = (
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(Role, Role.id == RolePermission.role_id)
            .join(OrganizationMember, OrganizationMember.role_id == Role.id)
            .join(WorkspaceMember, WorkspaceMember.user_id == OrganizationMember.user_id)
            .where(
                WorkspaceMember.user_id == user_id,
                WorkspaceMember.workspace_id == workspace_id,
                Role.name == "owner",
            )
        )
        org_res = await self.db.execute(org_stmt)
        org_perms = set(org_res.scalars().all())
        perms.update(org_perms)

        if self.redis:
            try:
                await self.redis.setex(cache_key, CACHE_TTL, json.dumps(list(perms)))
            except Exception as e:
                logger.warning(f"Failed to write permissions to cache: {e}")

        return perms

    async def get_user_organization_permissions(self, user_id: uuid.UUID, org_id: uuid.UUID) -> Set[str]:
        """Resolves permissions for a user in an organization."""
        cache_key = USER_PERMS_CACHE_KEY.format(
            user_id=str(user_id), scope_type="org", scope_id=str(org_id)
        )

        if self.redis:
            try:
                cached = await self.redis.get(cache_key)
                if cached:
                    return set(json.loads(cached.decode()))
            except Exception as e:
                logger.warning(f"Failed to read permissions from cache: {e}")

        # Resolve from DB
        stmt = (
            select(Permission.name)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(Role, Role.id == RolePermission.role_id)
            .join(OrganizationMember, OrganizationMember.role_id == Role.id)
            .where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.organization_id == org_id,
            )
        )
        res = await self.db.execute(stmt)
        perms = set(res.scalars().all())

        if self.redis:
            try:
                await self.redis.setex(cache_key, CACHE_TTL, json.dumps(list(perms)))
            except Exception as e:
                logger.warning(f"Failed to write permissions to cache: {e}")

        return perms

    async def has_workspace_permission(
        self, user_id: uuid.UUID, workspace_id: uuid.UUID, permission: str
    ) -> bool:
        perms = await self.get_user_workspace_permissions(user_id, workspace_id)
        return permission in perms or "admin" in perms or "owner" in perms

    async def has_organization_permission(
        self, user_id: uuid.UUID, org_id: uuid.UUID, permission: str
    ) -> bool:
        perms = await self.get_user_organization_permissions(user_id, org_id)
        return permission in perms or "admin" in perms or "owner" in perms

    async def clear_user_permissions_cache(
        self, user_id: uuid.UUID, scope_type: str, scope_id: uuid.UUID
    ) -> None:
        if self.redis:
            cache_key = USER_PERMS_CACHE_KEY.format(
                user_id=str(user_id), scope_type=scope_type, scope_id=str(scope_id)
            )
            await self.redis.delete(cache_key)

    # ------------------------------------------------------------------
    # RBAC Core Config & Seeding
    # ------------------------------------------------------------------

    async def create_role_with_permissions(self, name: str, description: str, permission_names: List[str]) -> Role:
        stmt = select(Role).where(Role.name == name)
        res = await self.db.execute(stmt)
        role = res.scalars().first()
        if not role:
            role = Role(name=name, description=description, is_system=False)
            self.db.add(role)
            await self.db.flush()

        # Link permissions
        for perm_name in permission_names:
            perm_stmt = select(Permission).where(Permission.name == perm_name)
            perm_res = await self.db.execute(perm_stmt)
            perm = perm_res.scalars().first()
            if not perm:
                perm = Permission(name=perm_name, description=f"Permission {perm_name}")
                self.db.add(perm)
                await self.db.flush()

            # Link role-permission if not exists
            rp_stmt = select(RolePermission).where(
                RolePermission.role_id == role.id,
                RolePermission.permission_id == perm.id
            )
            rp_res = await self.db.execute(rp_stmt)
            if not rp_res.scalars().first():
                self.db.add(RolePermission(role_id=role.id, permission_id=perm.id))
        
        await self.db.flush()
        return role

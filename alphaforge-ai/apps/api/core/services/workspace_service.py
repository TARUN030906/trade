"""
WorkspaceService — CRUD, member management, switch active workspace.
"""
import uuid
import logging
from typing import List, Optional, Dict, Any
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
import redis.asyncio as aioredis

from core.models.foundation import Workspace, WorkspaceMember, Role, User

logger = logging.getLogger(__name__)
ACTIVE_WS_KEY = "active_workspace:{user_id}"


class WorkspaceService:
    def __init__(self, db: AsyncSession, redis: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis

    async def _get_or_create_role(self, name: str) -> Role:
        res = await self.db.execute(select(Role).where(Role.name == name))
        role = res.scalars().first()
        if not role:
            role = Role(name=name, description=f"{name} role", is_system=True)
            self.db.add(role)
            await self.db.flush()
        return role

    async def _get_member(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> Optional[WorkspaceMember]:
        res = await self.db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id,
            )
        )
        return res.scalars().first()

    async def _require_member(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> WorkspaceMember:
        member = await self._get_member(workspace_id, user_id)
        if not member:
            raise HTTPException(status_code=403, detail="Not a member of this workspace")
        return member

    async def _require_owner(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> WorkspaceMember:
        member = await self._require_member(workspace_id, user_id)
        role_res = await self.db.execute(select(Role).where(Role.id == member.role_id))
        role = role_res.scalars().first()
        if not role or role.name not in ("owner", "admin"):
            raise HTTPException(status_code=403, detail="Owner or admin permission required")
        return member

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    async def create_workspace(
        self,
        user_id: uuid.UUID,
        org_id: uuid.UUID,
        name: str,
        description: Optional[str] = None,
    ) -> Workspace:
        owner_role = await self._get_or_create_role("owner")
        workspace = Workspace(
            name=name,
            description=description,
            organization_id=org_id,
        )
        self.db.add(workspace)
        await self.db.flush()

        member = WorkspaceMember(
            workspace_id=workspace.id,
            user_id=user_id,
            role_id=owner_role.id,
        )
        self.db.add(member)
        await self.db.flush()
        logger.info(f"Workspace '{name}' created by user {user_id}")
        return workspace

    async def rename_workspace(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, name: str
    ) -> Workspace:
        await self._require_owner(workspace_id, user_id)
        res = await self.db.execute(select(Workspace).where(Workspace.id == workspace_id))
        workspace = res.scalars().first()
        if not workspace:
            raise HTTPException(status_code=404, detail="Workspace not found")
        workspace.name = name
        await self.db.flush()
        return workspace

    async def delete_workspace(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> None:
        await self._require_owner(workspace_id, user_id)
        await self.db.execute(delete(Workspace).where(Workspace.id == workspace_id))
        await self.db.flush()
        logger.info(f"Workspace {workspace_id} deleted by user {user_id}")

    async def list_user_workspaces(self, user_id: uuid.UUID) -> List[Dict[str, Any]]:
        res = await self.db.execute(
            select(Workspace, WorkspaceMember, Role)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .join(Role, Role.id == WorkspaceMember.role_id)
            .where(WorkspaceMember.user_id == user_id)
            .where(Workspace.is_deleted == False)
        )
        rows = res.all()
        return [
            {
                "id": str(ws.id),
                "name": ws.name,
                "description": ws.description,
                "organization_id": str(ws.organization_id),
                "role": role.name,
            }
            for ws, member, role in rows
        ]

    async def get_workspace(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> Workspace:
        await self._require_member(workspace_id, user_id)
        res = await self.db.execute(select(Workspace).where(Workspace.id == workspace_id))
        ws = res.scalars().first()
        if not ws:
            raise HTTPException(status_code=404, detail="Workspace not found")
        return ws

    # ------------------------------------------------------------------
    # Switch active workspace (Redis-backed)
    # ------------------------------------------------------------------

    async def switch_workspace(self, user_id: uuid.UUID, workspace_id: uuid.UUID) -> None:
        await self._require_member(workspace_id, user_id)
        if self.redis:
            key = ACTIVE_WS_KEY.format(user_id=str(user_id))
            await self.redis.set(key, str(workspace_id), ex=86400)

    async def get_active_workspace_id(self, user_id: uuid.UUID) -> Optional[uuid.UUID]:
        if not self.redis:
            return None
        key = ACTIVE_WS_KEY.format(user_id=str(user_id))
        val = await self.redis.get(key)
        return uuid.UUID(val.decode()) if val else None

    # ------------------------------------------------------------------
    # Member management
    # ------------------------------------------------------------------

    async def get_members(self, workspace_id: uuid.UUID, requester_id: uuid.UUID) -> List[Dict[str, Any]]:
        await self._require_member(workspace_id, requester_id)
        res = await self.db.execute(
            select(WorkspaceMember, User, Role)
            .join(User, User.id == WorkspaceMember.user_id)
            .join(Role, Role.id == WorkspaceMember.role_id)
            .where(WorkspaceMember.workspace_id == workspace_id)
        )
        rows = res.all()
        return [
            {
                "user_id": str(user.id),
                "username": user.username,
                "display_name": user.display_name,
                "email": user.email,
                "role": role.name,
                "joined_at": member.created_at.isoformat(),
            }
            for member, user, role in rows
        ]

    async def add_member(
        self,
        workspace_id: uuid.UUID,
        target_user_id: uuid.UUID,
        role_name: str,
        requester_id: uuid.UUID,
    ) -> WorkspaceMember:
        await self._require_owner(workspace_id, requester_id)

        existing = await self._get_member(workspace_id, target_user_id)
        if existing:
            raise HTTPException(status_code=400, detail="User already a member of this workspace")

        role = await self._get_or_create_role(role_name)
        member = WorkspaceMember(
            workspace_id=workspace_id,
            user_id=target_user_id,
            role_id=role.id,
        )
        self.db.add(member)
        await self.db.flush()
        return member

    async def remove_member(
        self,
        workspace_id: uuid.UUID,
        target_user_id: uuid.UUID,
        requester_id: uuid.UUID,
    ) -> None:
        await self._require_owner(workspace_id, requester_id)
        await self.db.execute(
            delete(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == target_user_id,
            )
        )
        await self.db.flush()

    async def update_member_role(
        self,
        workspace_id: uuid.UUID,
        target_user_id: uuid.UUID,
        role_name: str,
        requester_id: uuid.UUID,
    ) -> WorkspaceMember:
        await self._require_owner(workspace_id, requester_id)
        member = await self._require_member(workspace_id, target_user_id)
        role = await self._get_or_create_role(role_name)
        member.role_id = role.id
        await self.db.flush()
        return member

from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from core.models.foundation import User, WorkspaceMember, RolePermission, Permission, Role
from core.routers.identity import get_current_user
from database import get_db_session

class PermissionChecker:
    """
    FastAPI dependency checker verifying that the logged-in user possesses
    the required permission for the specified workspace.
    """
    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    async def __call__(
        self,
        workspace_id: uuid.UUID,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db_session)
    ) -> bool:
        # 1. Fetch user's membership role in the workspace
        stmt = select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == current_user.id
        )
        res = await db.execute(stmt)
        member = res.scalars().first()
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access forbidden: Not a member of this workspace"
            )

        # 2. Fetch role name to check override
        stmt_role = select(Role).where(Role.id == member.role_id)
        res_role = await db.execute(stmt_role)
        role = res_role.scalars().first()
        if role and role.name in ["owner", "admin"]:
            # Owner & Admin roles bypass individual atomic checks
            return True

        # 3. Check specific permission mappings
        stmt_perm = select(Permission).join(RolePermission).where(
            RolePermission.role_id == member.role_id,
            Permission.name == self.required_permission
        )
        res_perm = await db.execute(stmt_perm)
        perm = res_perm.scalars().first()
        if not perm:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: Missing required workspace permission '{self.required_permission}'"
            )
            
        return True

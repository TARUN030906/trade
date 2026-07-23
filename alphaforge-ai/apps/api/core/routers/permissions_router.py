"""
Permissions router — querying permissions and current user resolved workspace permissions list.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import Permission, User
from core.services.permission_service import PermissionService
from core.schemas.identity import PermissionSchema

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.get("", response_model=List[PermissionSchema])
async def list_permissions(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    stmt = select(Permission).order_by(Permission.name)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/me/workspaces/{workspace_id}", response_model=List[str])
async def get_my_workspace_permissions(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    perm_service = PermissionService(db, redis_client)
    perms = await perm_service.get_user_workspace_permissions(current_user.id, workspace_id)
    return list(perms)

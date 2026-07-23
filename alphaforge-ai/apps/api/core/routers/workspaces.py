"""
Workspaces router — workspaces CRUD, active workspace selector, and workspace invitations.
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
from core.services.workspace_service import WorkspaceService
from core.schemas.identity import (
    WorkspaceCreateRequest, WorkspaceUpdateRequest, WorkspaceMemberAddRequest,
    WorkspaceMemberRoleUpdateRequest, WorkspaceMemberResponseSchema
)

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.get("")
async def get_workspaces(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    return await ws_service.list_user_workspaces(current_user.id)


@router.post("")
async def create_workspace(
    payload: WorkspaceCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    ws_service = WorkspaceService(db, redis_client)
    workspace = await ws_service.create_workspace(
        user_id=current_user.id,
        org_id=payload.organization_id,
        name=payload.name,
        description=payload.description,
    )
    await db.commit()
    return {
        "id": str(workspace.id),
        "name": workspace.name,
        "description": workspace.description,
        "organization_id": str(workspace.organization_id),
    }


@router.put("/{workspace_id}")
async def rename_workspace(
    workspace_id: UUID,
    payload: WorkspaceUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    ws = await ws_service.rename_workspace(
        workspace_id=workspace_id,
        user_id=current_user.id,
        name=payload.name,
    )
    await db.commit()
    return {"id": str(ws.id), "name": ws.name}


@router.delete("/{workspace_id}")
async def delete_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    ws_service = WorkspaceService(db, redis_client)
    await ws_service.delete_workspace(workspace_id, current_user.id)
    await db.commit()
    return {"message": "Workspace successfully deleted"}


@router.post("/{workspace_id}/switch")
async def switch_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    ws_service = WorkspaceService(db, redis_client)
    await ws_service.switch_workspace(current_user.id, workspace_id)
    return {"message": f"Successfully switched to workspace {workspace_id}"}


@router.get("/active-id")
async def get_active_workspace_id(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client),
):
    ws_service = WorkspaceService(db, redis_client)
    active_id = await ws_service.get_active_workspace_id(current_user.id)
    return {"active_id": str(active_id) if active_id else None}


# ------------------------------------------------------------------
# Workspace Members
# ------------------------------------------------------------------

@router.get("/{workspace_id}/members", response_model=List[WorkspaceMemberResponseSchema])
async def list_workspace_members(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    return await ws_service.get_members(workspace_id, current_user.id)


@router.post("/{workspace_id}/members", response_model=WorkspaceMemberResponseSchema)
async def add_workspace_member(
    workspace_id: UUID,
    payload: WorkspaceMemberAddRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    member = await ws_service.add_member(
        workspace_id=workspace_id,
        target_user_id=payload.user_id,
        role_name=payload.role,
        requester_id=current_user.id,
    )
    await db.commit()
    
    # Fetch member profile details to return consistent schema output
    from core.models.foundation import User as UserModel, Role as RoleModel
    user_res = await db.execute(select(UserModel).where(UserModel.id == member.user_id))
    user = user_res.scalars().first()
    role_res = await db.execute(select(RoleModel).where(RoleModel.id == member.role_id))
    role = role_res.scalars().first()

    return {
        "user_id": member.user_id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "role": role.name,
        "joined_at": member.created_at.isoformat(),
    }


@router.put("/{workspace_id}/members/{user_id}", response_model=WorkspaceMemberResponseSchema)
async def update_workspace_member_role(
    workspace_id: UUID,
    user_id: UUID,
    payload: WorkspaceMemberRoleUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    member = await ws_service.update_member_role(
        workspace_id=workspace_id,
        target_user_id=user_id,
        role_name=payload.role,
        requester_id=current_user.id,
    )
    await db.commit()

    from core.models.foundation import User as UserModel, Role as RoleModel
    user_res = await db.execute(select(UserModel).where(UserModel.id == member.user_id))
    user = user_res.scalars().first()
    role_res = await db.execute(select(RoleModel).where(RoleModel.id == member.role_id))
    role = role_res.scalars().first()

    return {
        "user_id": member.user_id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "role": role.name,
        "joined_at": member.created_at.isoformat(),
    }


@router.delete("/{workspace_id}/members/{user_id}")
async def remove_workspace_member(
    workspace_id: UUID,
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    ws_service = WorkspaceService(db)
    await ws_service.remove_member(workspace_id, user_id, current_user.id)
    await db.commit()
    return {"message": "Member successfully removed from workspace"}

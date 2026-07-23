"""
Organizations router — organization create, list, invite members, accept invite and member role updates.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.services.organization_service import OrganizationService
from core.schemas.identity import (
    OrganizationCreateRequest, OrganizationInviteRequest, OrganizationInviteAcceptRequest,
    OrganizationMemberResponseSchema
)

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("")
async def list_organizations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    return await org_service.list_user_organizations(current_user.id)


@router.post("")
async def create_organization(
    payload: OrganizationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    org = await org_service.create_organization(
        owner_id=current_user.id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
    )
    await db.commit()
    return {"id": str(org.id), "name": org.name, "slug": org.slug, "description": org.description}


@router.get("/{org_id}/members", response_model=List[OrganizationMemberResponseSchema])
async def list_organization_members(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    return await org_service.list_members(org_id, current_user.id)


@router.post("/{org_id}/invite")
async def invite_member(
    org_id: UUID,
    payload: OrganizationInviteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    invite = await org_service.invite_member(
        org_id=org_id,
        email=payload.email,
        role_name=payload.role,
        inviter_id=current_user.id,
    )
    await db.commit()
    return {"message": f"Invitation successfully sent to {payload.email}", "token": invite.token}


@router.post("/accept-invitation")
async def accept_invitation(
    payload: OrganizationInviteAcceptRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    member = await org_service.accept_invitation(payload.token, current_user.id)
    await db.commit()
    return {"message": "Successfully joined organization", "organization_id": str(member.organization_id)}


@router.put("/{org_id}/members/{user_id}")
async def update_member_role(
    org_id: UUID,
    user_id: UUID,
    payload: OrganizationInviteRequest,  # Reuse role schema
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    member = await org_service.update_member_role(
        org_id=org_id,
        target_user_id=user_id,
        role_name=payload.role,
        requester_id=current_user.id,
    )
    await db.commit()
    return {"message": "Member role updated successfully"}


@router.delete("/{org_id}/members/{user_id}")
async def remove_member(
    org_id: UUID,
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    org_service = OrganizationService(db)
    await org_service.remove_member(org_id, user_id, current_user.id)
    await db.commit()
    return {"message": "Member successfully removed from organization"}

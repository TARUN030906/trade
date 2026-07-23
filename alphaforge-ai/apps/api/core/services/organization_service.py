"""
OrganizationService — organization CRUD, member roles, invitations, onboarding.
"""
import uuid
import logging
import secrets
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from core.models.foundation import Organization, OrganizationMember, OrganizationInvitation, Role, User, Workspace, WorkspaceMember
from core.utils.email import send_email
from config import settings

logger = logging.getLogger(__name__)


class OrganizationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_or_create_role(self, name: str) -> Role:
        res = await self.db.execute(select(Role).where(Role.name == name))
        role = res.scalars().first()
        if not role:
            role = Role(name=name, description=f"{name} role", is_system=True)
            self.db.add(role)
            await self.db.flush()
        return role

    async def _is_org_owner_or_admin(self, org_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        res = await self.db.execute(
            select(OrganizationMember)
            .join(Role, Role.id == OrganizationMember.role_id)
            .where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == user_id,
                Role.name.in_(["owner", "admin"]),
            )
        )
        return res.scalars().first() is not None

    async def _require_org_owner_or_admin(self, org_id: uuid.UUID, user_id: uuid.UUID):
        if not await self._is_org_owner_or_admin(org_id, user_id):
            raise HTTPException(
                status_code=403,
                detail="Operations restricted to organization owner or admin only",
            )

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    async def create_organization(
        self, owner_id: uuid.UUID, name: str, slug: str, description: Optional[str] = None
    ) -> Organization:
        # Check slug unique
        slug_check = await self.db.execute(
            select(Organization).where(Organization.slug == slug)
        )
        if slug_check.scalars().first():
            raise HTTPException(status_code=400, detail="Organization slug is already in use")

        org = Organization(
            name=name,
            slug=slug,
            owner_id=owner_id,
            description=description,
        )
        self.db.add(org)
        await self.db.flush()

        role = await self._get_or_create_role("owner")
        member = OrganizationMember(
            organization_id=org.id,
            user_id=owner_id,
            role_id=role.id,
        )
        self.db.add(member)
        await self.db.flush()

        logger.info(f"Created organization {name} with OWNER {owner_id}")
        return org

    async def get_organization(self, org_id: uuid.UUID, user_id: uuid.UUID) -> Organization:
        # Check if user is a member of this organization
        res = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == user_id,
            )
        )
        if not res.scalars().first():
            raise HTTPException(status_code=403, detail="Access denied to this organization")

        res_org = await self.db.execute(select(Organization).where(Organization.id == org_id))
        org = res_org.scalars().first()
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        return org

    async def list_user_organizations(self, user_id: uuid.UUID) -> List[Dict[str, Any]]:
        res = await self.db.execute(
            select(Organization, Role)
            .join(OrganizationMember, OrganizationMember.organization_id == Organization.id)
            .join(Role, Role.id == OrganizationMember.role_id)
            .where(OrganizationMember.user_id == user_id)
            .where(Organization.is_deleted == False)
        )
        rows = res.all()
        return [
            {
                "id": str(org.id),
                "name": org.name,
                "slug": org.slug,
                "description": org.description,
                "role": role.name,
            }
            for org, role in rows
        ]

    # ------------------------------------------------------------------
    # Member & Invite Management
    # ------------------------------------------------------------------

    async def list_members(self, org_id: uuid.UUID, user_id: uuid.UUID) -> List[Dict[str, Any]]:
        # Verify user is in org first
        res = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == user_id,
            )
        )
        if not res.scalars().first():
            raise HTTPException(status_code=403, detail="Access denied")

        res_members = await self.db.execute(
            select(OrganizationMember, User, Role)
            .join(User, User.id == OrganizationMember.user_id)
            .join(Role, Role.id == OrganizationMember.role_id)
            .where(OrganizationMember.organization_id == org_id)
        )
        rows = res_members.all()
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

    async def invite_member(
        self,
        org_id: uuid.UUID,
        email: str,
        role_name: str,
        inviter_id: uuid.UUID,
    ) -> OrganizationInvitation:
        await self._require_org_owner_or_admin(org_id, inviter_id)

        # Check if user is already a member
        res_user = await self.db.execute(select(User).where(User.email == email))
        user = res_user.scalars().first()
        if user:
            existing_member = await self.db.execute(
                select(OrganizationMember).where(
                    OrganizationMember.organization_id == org_id,
                    OrganizationMember.user_id == user.id,
                )
            )
            if existing_member.scalars().first():
                raise HTTPException(
                    status_code=400,
                    detail="User is already a member of this organization",
                )

        target_role = await self._get_or_create_role(role_name)

        # Create invitation token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)

        invite = OrganizationInvitation(
            organization_id=org_id,
            inviter_id=inviter_id,
            email=email,
            role_id=target_role.id,
            token=token,
            expires_at=expires_at,
        )
        self.db.add(invite)
        await self.db.flush()

        # Send invite email
        org_res = await self.db.execute(select(Organization).where(Organization.id == org_id))
        org = org_res.scalars().first()
        inviter_res = await self.db.execute(select(User).where(User.id == inviter_id))
        inviter = inviter_res.scalars().first()

        invite_url = f"{settings.FRONTEND_URL}/register?invite_token={token}"
        org_name = org.name if org else "an organization"
        inviter_name = inviter.display_name or inviter.username if inviter else "someone"

        await send_email(
            to=email,
            subject=f"Invitation to join {org_name} on AlphaForge AI",
            body=(
                f"{inviter_name} has invited you to join the organization '{org_name}' on AlphaForge AI.\n\n"
                f"Sign up or log in using this link to accept the invitation:\n{invite_url}\n\n"
                "This invitation expires in 7 days."
            ),
        )
        logger.info(f"Organization invite sent to {email} for org {org_id}")
        return invite

    async def accept_invitation(self, token: str, user_id: uuid.UUID) -> OrganizationMember:
        res = await self.db.execute(
            select(OrganizationInvitation).where(
                OrganizationInvitation.token == token,
                OrganizationInvitation.is_revoked == False,
                OrganizationInvitation.accepted_at == None,
            )
        )
        invite = res.scalars().first()
        if not invite:
            raise HTTPException(
                status_code=400,
                detail="Invalid, revoked, or already accepted invitation",
            )
        if invite.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Invitation has expired")

        # Verify user matches invite email
        user_res = await self.db.execute(select(User).where(User.id == user_id))
        user = user_res.scalars().first()
        if not user or user.email.lower() != invite.email.lower():
            raise HTTPException(
                status_code=400,
                detail="Invitation email address does not match this user account",
            )

        # Mark accepted
        invite.accepted_at = datetime.now(timezone.utc)

        # Check existing member
        member_res = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == invite.organization_id,
                OrganizationMember.user_id == user_id,
            )
        )
        member = member_res.scalars().first()
        if not member:
            role_id = invite.role_id
            if not role_id:
                member_role = await self._get_or_create_role("member")
                role_id = member_role.id

            member = OrganizationMember(
                organization_id=invite.organization_id,
                user_id=user_id,
                role_id=role_id,
            )
            self.db.add(member)
            await self.db.flush()

            # Also join Default Workspaces of this organization
            workspaces_res = await self.db.execute(
                select(Workspace).where(
                    Workspace.organization_id == invite.organization_id,
                    Workspace.is_deleted == False,
                )
            )
            workspaces = workspaces_res.scalars().all()
            ws_role = await self._get_or_create_role("member")
            for ws in workspaces:
                # Add to workspace if not already present
                ws_member_res = await self.db.execute(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == ws.id,
                        WorkspaceMember.user_id == user_id,
                    )
                )
                if not ws_member_res.scalars().first():
                    ws_member = WorkspaceMember(
                        workspace_id=ws.id,
                        user_id=user_id,
                        role_id=ws_role.id,
                    )
                    self.db.add(ws_member)

            await self.db.flush()

        logger.info(f"Invitation accepted by {user_id} for org {invite.organization_id}")
        return member

    async def update_member_role(
        self,
        org_id: uuid.UUID,
        target_user_id: uuid.UUID,
        role_name: str,
        requester_id: uuid.UUID,
    ) -> OrganizationMember:
        await self._require_org_owner_or_admin(org_id, requester_id)
        if target_user_id == requester_id:
            raise HTTPException(status_code=400, detail="Cannot change your own role")

        res = await self.db.execute(
            select(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == target_user_id,
            )
        )
        member = res.scalars().first()
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")

        role = await self._get_or_create_role(role_name)
        member.role_id = role.id

        await self.db.flush()
        return member

    async def remove_member(
        self, org_id: uuid.UUID, target_user_id: uuid.UUID, requester_id: uuid.UUID
    ) -> None:
        await self._require_org_owner_or_admin(org_id, requester_id)
        if target_user_id == requester_id:
            raise HTTPException(status_code=400, detail="Cannot remove yourself from organization")

        await self.db.execute(
            delete(OrganizationMember).where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.user_id == target_user_id,
            )
        )

        # Remove from all workspaces in organization
        ws_ids_res = await self.db.execute(
            select(Workspace.id).where(Workspace.organization_id == org_id)
        )
        ws_ids = ws_ids_res.scalars().all()
        if ws_ids:
            await self.db.execute(
                delete(WorkspaceMember).where(
                    WorkspaceMember.workspace_id.in_(ws_ids),
                    WorkspaceMember.user_id == target_user_id,
                )
            )

        await self.db.flush()
        logger.info(f"User {target_user_id} removed from org {org_id} by {requester_id}")

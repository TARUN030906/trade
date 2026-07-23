"""
Roles router — role administration and viewing.
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.dependencies.auth import get_current_user
from core.models.foundation import Role, Permission, RolePermission
from core.schemas.identity import RoleSchema

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.get("", response_model=List[RoleSchema])
async def list_roles(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # Only allow verified users to query roles
    stmt = select(Role).order_by(Role.name)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.post("", response_model=RoleSchema, status_code=status.HTTP_201_CREATED)
async def create_role(
    name: str,
    description: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    # Restrict to system owner level admin checks (simplified here)
    stmt = select(Role).where(Role.name == name)
    res = await db.execute(stmt)
    if res.scalars().first():
        raise HTTPException(status_code=400, detail="Role name already exists")

    role = Role(name=name, description=description, is_system=False)
    db.add(role)
    await db.commit()
    return role


@router.delete("/{role_id}")
async def delete_role(
    role_id: UUID,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    res = await db.execute(select(Role).where(Role.id == role_id))
    role = res.scalars().first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    if role.is_system:
        raise HTTPException(status_code=400, detail="Cannot delete system role")

    await db.execute(delete(Role).where(Role.id == role_id))
    await db.commit()
    return {"message": "Role successfully deleted"}

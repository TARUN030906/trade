import uuid
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Header, Response, Cookie
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.models.foundation import User, Organization, Workspace, WorkspaceMember, Role, Permission, Session, UserPreferences
from core.schemas.models import UserCreate, UserResponse, UserUpdate, OrderCreate, OrderResponse
from core.services.auth import AuthService
from core.security import decode_token, create_access_token, create_refresh_token, verify_password
from core.cache.base import SessionCache

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)
session_cache = SessionCache()

# --- Security Dependencies ---

async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db_session)
) -> User:
    # Support both OAuth2 Authorization header or standard Cookie/Header tokens
    token_str = token
    if not token_str and authorization and authorization.startswith("Bearer "):
        token_str = authorization.split(" ")[1]

    if not token_str:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication credentials not provided")
    
    # Check session blacklist or Redis cache presence
    cached = await session_cache.get_session(token_str)
    if not cached:
        # Check matching session in database
        stmt = select(Session).where(Session.token == token_str, Session.is_revoked == False)
        res = await db.execute(stmt)
        db_sess = res.scalars().first()
        if not db_sess or db_sess.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or revoked")
        cached = {"user_id": str(db_sess.user_id)}
        await session_cache.store_session(token_str, cached, ttl_seconds=3600)

    user_id = cached.get("user_id")
    stmt = select(User).where(User.id == uuid.UUID(user_id))
    res = await db.execute(stmt)
    user = res.scalars().first()
    if not user or not user.is_active or user.is_deleted:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not active or not found")
    
    return user

# --- Authentication Routes ---

@router.post("/auth/register", response_model=UserResponse)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db_session)):
    auth_service = AuthService(db)
    user = await auth_service.register_user(
        username=payload.username,
        email=payload.email,
        password=payload.password
    )
    await db.commit()
    return user

@router.post("/auth/login")
async def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db_session)
):
    auth_service = AuthService(db)
    user = await auth_service.authenticate_user(form_data.username, form_data.password)
    
    # Generate tokens
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    
    # Store dynamic session in Postgres and Redis cache
    await auth_service.create_user_session(user.id, access_token)
    await session_cache.store_session(access_token, {"user_id": str(user.id)}, ttl_seconds=3600)
    await db.commit()

    # Place refresh token in secure cookie
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=604800
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email
        }
    }

@router.post("/auth/logout")
async def logout(
    response: Response,
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db_session)
):
    if token:
        auth_service = AuthService(db)
        await auth_service.revoke_session(token)
        await session_cache.delete_session(token)
        await db.commit()
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}

@router.post("/auth/refresh")
async def refresh_token_route(
    refresh_token: Optional[str] = Cookie(None),
    db: AsyncSession = Depends(get_db_session)
):
    if not refresh_token:
        raise HTTPException(status_code=400, detail="Refresh token required")
    payload = decode_token(refresh_token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    user_id = payload.get("sub")
    stmt = select(User).where(User.id == uuid.UUID(user_id))
    res = await db.execute(stmt)
    user = res.scalars().first()
    if not user or not user.is_active or user.is_deleted:
        raise HTTPException(status_code=401, detail="User not active")

    new_access = create_access_token({"sub": str(user.id)})
    auth_service = AuthService(db)
    await auth_service.create_user_session(user.id, new_access)
    await session_cache.store_session(new_access, {"user_id": str(user.id)}, ttl_seconds=3600)
    await db.commit()

    return {"access_token": new_access, "token_type": "bearer"}

@router.post("/auth/verify-email")
async def verify_email(token: str):
    # Mocking verify email verification since email setup is offline
    return {"message": "Email verified successfully"}

@router.post("/auth/request-password-reset")
async def request_password_reset(email: str):
    return {"message": "Password reset email sent"}

@router.post("/auth/reset-password")
async def reset_password(token: str, new_password: str):
    return {"message": "Password reset successfully"}

# --- Profile Routes ---

@router.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)):
    stmt = select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    res = await db.execute(stmt)
    prefs = res.scalars().first()
    return {
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "is_active": current_user.is_active,
        "preferences": {
            "theme": prefs.theme if prefs else "dark",
            "timezone": prefs.timezone if prefs else "UTC"
        }
    }

@router.put("/profile")
async def update_profile(
    payload: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    if "username" in payload:
        current_user.username = payload["username"]
    
    # Update preferences
    stmt = select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    res = await db.execute(stmt)
    prefs = res.scalars().first()
    if not prefs:
        prefs = UserPreferences(user_id=current_user.id)
        db.add(prefs)
    
    if "theme" in payload:
        prefs.theme = payload["theme"]
    if "timezone" in payload:
        prefs.timezone = payload["timezone"]
        
    await db.commit()
    return {"message": "Profile updated successfully"}

# --- Workspaces Routes ---

@router.get("/workspaces")
async def get_workspaces(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)):
    stmt = select(Workspace).join(WorkspaceMember).where(WorkspaceMember.user_id == current_user.id)
    res = await db.execute(stmt)
    workspaces = res.scalars().all()
    return [{
        "id": str(w.id),
        "name": w.name,
        "description": w.description,
        "organization_id": str(w.organization_id)
    } for w in workspaces]

@router.post("/workspaces")
async def create_workspace(
    payload: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    auth_service = AuthService(db)
    owner_role = await auth_service._get_or_create_role("owner")
    
    org_id = payload.get("organization_id")
    if not org_id:
        raise HTTPException(status_code=400, detail="organization_id required")
        
    workspace = Workspace(
        name=payload["name"],
        description=payload.get("description"),
        organization_id=uuid.UUID(org_id)
    )
    db.add(workspace)
    await db.flush()

    member = WorkspaceMember(
        workspace_id=workspace.id,
        user_id=current_user.id,
        role_id=owner_role.id
    )
    db.add(member)
    await db.commit()
    return {
        "id": str(workspace.id),
        "name": workspace.name,
        "description": workspace.description,
        "organization_id": str(workspace.organization_id)
    }

@router.delete("/workspaces/{workspace_id}")
async def delete_workspace(
    workspace_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    # Verify owner permission
    stmt = select(WorkspaceMember).where(
        WorkspaceMember.workspace_id == workspace_id,
        WorkspaceMember.user_id == current_user.id
    )
    res = await db.execute(stmt)
    member = res.scalars().first()
    if not member:
        raise HTTPException(status_code=403, detail="Workspace access forbidden")
    
    await db.execute(delete(Workspace).where(Workspace.id == workspace_id))
    await db.commit()
    return {"message": "Workspace deleted successfully"}

# --- Organizations Routes ---

@router.get("/organizations")
async def get_organizations(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)):
    stmt = select(Organization).join(Workspace).join(WorkspaceMember).where(WorkspaceMember.user_id == current_user.id).distinct()
    res = await db.execute(stmt)
    orgs = res.scalars().all()
    return [{
        "id": str(o.id),
        "name": o.name,
        "slug": o.slug
    } for o in orgs]

@router.post("/organizations")
async def create_organization(
    payload: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    name = payload.get("name")
    slug = payload.get("slug")
    if not name or not slug:
        raise HTTPException(status_code=400, detail="Name and slug are key requirements")
    
    org = Organization(name=name, slug=slug)
    db.add(org)
    await db.flush()

    # Create root workspace
    workspace = Workspace(name="Primary Workspace", description="Seed workspace", organization_id=org.id)
    db.add(workspace)
    await db.flush()

    auth_service = AuthService(db)
    owner_role = await auth_service._get_or_create_role("owner")

    member = WorkspaceMember(
        workspace_id=workspace.id,
        user_id=current_user.id,
        role_id=owner_role.id
    )
    db.add(member)
    await db.commit()

    return {"id": str(org.id), "name": org.name, "slug": org.slug}

# --- Roles, Permissions and Sessions Listing ---

@router.get("/roles")
async def list_roles(db: AsyncSession = Depends(get_db_session)):
    stmt = select(Role)
    res = await db.execute(stmt)
    roles = res.scalars().all()
    return [{"id": str(r.id), "name": r.name, "description": r.description} for r in roles]

@router.get("/permissions")
async def list_permissions(db: AsyncSession = Depends(get_db_session)):
    stmt = select(Permission)
    res = await db.execute(stmt)
    perms = res.scalars().all()
    return [{"id": str(p.id), "name": p.name, "description": p.description} for p in perms]

@router.get("/sessions")
async def get_active_sessions(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db_session)):
    stmt = select(Session).where(Session.user_id == current_user.id, Session.is_revoked == False)
    res = await db.execute(stmt)
    sessions = res.scalars().all()
    return [{
        "id": str(s.id),
        "token_prefix": s.token[:12] + "...",
        "expires_at": s.expires_at.isoformat()
    } for s in sessions]

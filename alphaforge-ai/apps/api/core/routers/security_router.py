import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.routers.identity import get_current_user
from core.models.foundation import User
from core.models.security import SecurityPolicy, SystemSecret, SecurityIncident, SecurityPostureSnapshot, SecurityAuditLogEntry
from core.services.personalization.security_service import PostureCompilerService, SecretsConfigManager, SessionSecurityManager

router = APIRouter(prefix="/security", tags=["Security, Identity & Compliance"])

# --- Security Posture Endpoints ---

@router.get("/posture", response_model=Dict[str, Any])
async def get_security_posture(
    org_id: uuid.UUID = Query(..., description="Organization scope for security metrics compilation"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Compiles and yields an immutable Security Posture snapshot review."""
    snapshot = await PostureCompilerService.compile_posture_snapshot(db, org_id)
    return snapshot.to_dict()


# --- Security Policies Endpoints ---

@router.get("/policies", response_model=List[Dict[str, Any]])
async def list_security_policies(
    org_id: uuid.UUID = Query(..., description="Organization scope"),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Retrieves config parameters for organization security policy directives."""
    stmt = select(SecurityPolicy).where(SecurityPolicy.organization_id == org_id)
    res = await db.execute(stmt)
    policies = res.scalars().all()
    return [p.to_dict() for p in policies]

@router.post("/policies", response_model=Dict[str, Any])
async def configure_security_policy(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Configure or add active policy settings parameters."""
    org_id = uuid.UUID(payload["organization_id"])
    
    stmt = select(SecurityPolicy).where(
        SecurityPolicy.organization_id == org_id,
        SecurityPolicy.name == payload["name"]
    )
    res = await db.execute(stmt)
    policy = res.scalars().first()
    
    if policy:
        policy.mfa_required = payload.get("mfa_required", policy.mfa_required)
        policy.session_timeout_minutes = payload.get("session_timeout_minutes", policy.session_timeout_minutes)
        policy.max_concurrent_sessions = payload.get("max_concurrent_sessions", policy.max_concurrent_sessions)
    else:
        policy = SecurityPolicy(
            organization_id=org_id,
            name=payload["name"],
            mfa_required=payload.get("mfa_required", False),
            password_complexity=payload.get("password_complexity", {}),
            allowed_ip_ranges=payload.get("allowed_ip_ranges", []),
            session_timeout_minutes=payload.get("session_timeout_minutes", 60),
            max_concurrent_sessions=payload.get("max_concurrent_sessions", 5),
            is_active=True
        )
        db.add(policy)
        
    await db.commit()
    return policy.to_dict()


# --- Incident & Response Endpoints ---

@router.get("/incidents", response_model=List[Dict[str, Any]])
async def list_security_incidents(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Retrieve security incidents logged from brute force or API abuse checks."""
    stmt = select(SecurityIncident).order_by(SecurityIncident.timestamp.desc())
    res = await db.execute(stmt)
    incidents = res.scalars().all()
    return [i.to_dict() for i in incidents]

@router.post("/incidents/{incident_id}/triage")
async def triage_incident(
    incident_id: uuid.UUID,
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Triage security breach alerts status."""
    stmt = select(SecurityIncident).where(SecurityIncident.id == incident_id)
    res = await db.execute(stmt)
    incident = res.scalars().first()
    
    if not incident:
        raise HTTPException(status_code=404, detail="Security incident not found")
        
    incident.status = payload.get("status", "resolved")
    incident.triage_comment = payload.get("comment", "")
    incident.action_taken = payload.get("action_taken", "")
    
    db.add(incident)
    await db.commit()
    return incident.to_dict()


# --- Secrets Rotation Endpoints ---

@router.post("/secrets/rotate")
async def rotate_vault_key(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Trigger rotation verification sweeps for a critical credential name."""
    secret_key = payload["secret_key"]
    new_value = payload["secret_value"]
    
    secret = await SecretsConfigManager.store_secret(
        db=db,
        secret_key=secret_key,
        secret_value=new_value,
        secret_type=payload.get("secret_type", "credential")
    )
    
    audit_entry = SecurityAuditLogEntry(
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="rotate_secrets",
        resource_type="system_secret",
        details=f"Rotated secret key version for key: {secret_key}",
        ip_address="127.0.0.1"
    )
    db.add(audit_entry)
    await db.commit()
    return {"status": "rotated", "key": secret_key, "version": secret.version}


# --- Active Session Revocation Endpoints ---

@router.post("/sessions/revoke")
async def revoke_active_user_session(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    """Directly revoke a user session ID from cache store."""
    user_id = uuid.UUID(payload["user_id"])
    session_id = uuid.UUID(payload["session_id"])
    
    await SessionSecurityManager.revoke_session(user_id, session_id)
    
    audit_entry = SecurityAuditLogEntry(
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="revoke_session",
        resource_type="session_security",
        details=f"Admin revoked active session {session_id} for user {user_id}",
        ip_address="127.0.0.1"
    )
    db.add(audit_entry)
    await db.commit()
    return {"status": "revoked", "session_id": str(session_id)}

import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis
from pydantic import BaseModel, EmailStr

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.foundation import User
from core.services.collaboration_service import CollaborationService

router = APIRouter(prefix="/collaboration", tags=["Collaboration"])

# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------

class InviteRequest(BaseModel):
    workspace_id: uuid.UUID
    email: EmailStr
    role: str

class ShareRequest(BaseModel):
    workspace_id: uuid.UUID
    resource_type: str
    resource_id: str
    access_level: str
    visibility: str

class CommentCreateRequest(BaseModel):
    workspace_id: uuid.UUID
    resource_type: str
    resource_id: str
    content: str
    parent_id: Optional[uuid.UUID] = None
    metadata: Optional[Dict[str, Any]] = None

class CommentPinRequest(BaseModel):
    is_pinned: bool

class CommentResolveRequest(BaseModel):
    is_resolved: bool

class SubmitReviewRequest(BaseModel):
    workspace_id: uuid.UUID
    resource_type: str
    resource_id: str
    reviewer_ids: List[uuid.UUID]

class DecideReviewRequest(BaseModel):
    status: str  # approved, rejected
    comments: Optional[str] = None

class KnowledgeCreateRequest(BaseModel):
    workspace_id: uuid.UUID
    title: str
    content: str
    category: str
    metadata: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/workspaces/invite", status_code=status.HTTP_201_CREATED)
async def invite_member(
    payload: InviteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.invite_workspace_member(
        workspace_id=payload.workspace_id,
        inviter_id=current_user.id,
        email=payload.email,
        role_name=payload.role
    )
    await db.commit()
    return res


@router.post("/sharing")
async def configure_sharing(
    payload: ShareRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.share_resource(
        workspace_id=payload.workspace_id,
        resource_type=payload.resource_type,
        resource_id=payload.resource_id,
        shared_by=current_user.id,
        access_level=payload.access_level,
        visibility=payload.visibility
    )
    await db.commit()
    return {
        "id": str(res.id),
        "workspace_id": str(res.workspace_id),
        "resource_type": res.resource_type,
        "resource_id": res.resource_id,
        "access_level": res.access_level,
        "visibility": res.visibility
    }


@router.post("/comments", status_code=status.HTTP_201_CREATED)
async def create_comment(
    payload: CommentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.create_comment(
        workspace_id=payload.workspace_id,
        resource_type=payload.resource_type,
        resource_id=payload.resource_id,
        user_id=current_user.id,
        content=payload.content,
        parent_id=payload.parent_id,
        annotations_meta=payload.metadata
    )
    await db.commit()
    return {
        "id": str(res.id),
        "workspace_id": str(res.workspace_id),
        "resource_type": res.resource_type,
        "resource_id": res.resource_id,
        "user_id": str(res.user_id),
        "content": res.content,
        "parent_id": str(res.parent_id) if res.parent_id else None,
        "is_resolved": res.is_resolved,
        "is_pinned": res.is_pinned,
        "metadata": res.additional_metadata or {},
        "created_at": res.created_at.isoformat()
    }


@router.get("/comments")
async def list_comments(
    workspace_id: uuid.UUID,
    resource_type: str,
    resource_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = CollaborationService(db)
    # Check read permission
    if not await service.verify_permission(workspace_id, current_user.id, "read"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No read permission in this workspace")
    
    return await service.get_comments_tree(
        workspace_id=workspace_id,
        resource_type=resource_type,
        resource_id=resource_id
    )


@router.post("/comments/{comment_id}/pin")
async def pin_comment(
    comment_id: uuid.UUID,
    payload: CommentPinRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.pin_comment(comment_id=comment_id, user_id=current_user.id, is_pinned=payload.is_pinned)
    await db.commit()
    return {"id": str(res.id), "is_pinned": res.is_pinned}


@router.post("/comments/{comment_id}/resolve")
async def resolve_comment(
    comment_id: uuid.UUID,
    payload: CommentResolveRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.resolve_comment(comment_id=comment_id, user_id=current_user.id, is_resolved=payload.is_resolved)
    await db.commit()
    return {"id": str(res.id), "is_resolved": res.is_resolved}


@router.post("/workflows/submit")
async def submit_review(
    payload: SubmitReviewRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.submit_for_review(
        workspace_id=payload.workspace_id,
        resource_type=payload.resource_type,
        resource_id=payload.resource_id,
        requester_id=current_user.id,
        reviewer_ids=payload.reviewer_ids
    )
    await db.commit()
    return {
        "id": str(res.id),
        "status": res.status,
        "version": res.current_version,
        "version_count": res.version_count
    }


@router.post("/workflows/{workflow_id}/decide")
async def cast_decision(
    workflow_id: uuid.UUID,
    payload: DecideReviewRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.cast_approval_decision(
        workflow_id=workflow_id,
        approver_id=current_user.id,
        status=payload.status,
        comments=payload.comments
    )
    await db.commit()
    return {
        "id": str(res.id),
        "status": res.status,
        "comments": res.comments,
        "decided_at": res.decided_at.isoformat() if res.decided_at else None
    }


@router.get("/feed")
async def get_feed(
    workspace_id: uuid.UUID,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = CollaborationService(db)
    if not await service.verify_permission(workspace_id, current_user.id, "read"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No read permission in this workspace")
    
    return await service.get_activity_feed(workspace_id=workspace_id, limit=limit)


@router.post("/knowledge", status_code=status.HTTP_201_CREATED)
async def create_knowledge(
    payload: KnowledgeCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis_client: aioredis.Redis = Depends(get_redis_client)
):
    service = CollaborationService(db, redis_client)
    res = await service.create_knowledge_item(
        workspace_id=payload.workspace_id,
        user_id=current_user.id,
        title=payload.title,
        content=payload.content,
        category=payload.category,
        metadata=payload.metadata
    )
    await db.commit()
    return {
        "id": str(res.id),
        "title": res.title,
        "category": res.category,
        "created_at": res.created_at.isoformat()
    }


@router.get("/knowledge")
async def list_knowledge(
    workspace_id: uuid.UUID,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session)
):
    service = CollaborationService(db)
    if not await service.verify_permission(workspace_id, current_user.id, "read"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No read permission in this workspace")
    
    return await service.list_knowledge_items(workspace_id=workspace_id, category=category)

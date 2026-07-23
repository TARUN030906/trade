import uuid
import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy import select, update, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
import redis.asyncio as aioredis

from core.models.foundation import User, Workspace, WorkspaceMember, Role
from core.models.collaboration import (
    CollaborationEvent, CollaborationComment, SharedResource,
    ReviewWorkflow, ResourceApproval, KnowledgeItem
)

logger = logging.getLogger(__name__)

class CollaborationService:
    def __init__(self, db: AsyncSession, redis: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis

    # ---------------------------------------------------------------------------
    # Collaboration Event domain & Redis PubSub Publisher
    # ---------------------------------------------------------------------------
    async def log_collaboration_event(
        self,
        workspace_id: uuid.UUID,
        resource_type: str,
        resource_id: str,
        event_type: str,
        user_id: uuid.UUID,
        previous_version: Optional[str] = None,
        new_version: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        visibility_scope: str = "workspace",
        audit_ref: Optional[str] = None
    ) -> CollaborationEvent:
        """
        Creates and saves a CollaborationEvent, publishing it to Redis for real-time synchronization,
        subscribers, and feeds.
        """
        event = CollaborationEvent(
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            event_type=event_type,
            user_id=user_id,
            previous_version=previous_version,
            new_version=new_version,
            additional_metadata=metadata,
            visibility_scope=visibility_scope,
            audit_ref=audit_ref,
            created_at=datetime.now(timezone.utc)
        )
        self.db.add(event)
        await self.db.flush()

        # Publish event payload to Redis channel for live sync
        if self.redis:
            try:
                event_payload = {
                    "id": str(event.id),
                    "workspace_id": str(workspace_id),
                    "resource_type": resource_type,
                    "resource_id": resource_id,
                    "event_type": event_type,
                    "user_id": str(user_id),
                    "previous_version": previous_version,
                    "new_version": new_version,
                    "timestamp": event.created_at.isoformat(),
                    "metadata": metadata or {},
                    "visibility_scope": visibility_scope,
                    "audit_ref": audit_ref
                }
                # Publish general events
                await self.redis.publish("collaboration:events", json.dumps(event_payload))
                
                # Dynamic workspace channel
                ws_chan = f"workspace:{workspace_id}:events"
                await self.redis.publish(ws_chan, json.dumps(event_payload))
                
                # Active presence / sync update
                cache_key = f"collab:cache:{workspace_id}:{resource_type}:{resource_id}"
                await self.redis.set(cache_key, json.dumps(event_payload), ex=3600)
            except Exception as e:
                logger.error(f"Failed to publish collaboration event to redis: {e}")

        logger.info(f"Collaboration Event logged: {event_type} on {resource_type} ({resource_id})")
        return event

    # ---------------------------------------------------------------------------
    # Permission Verification (Owner, Administrator, Editor, Reviewer, Commenter, Viewer, Custom roles)
    # ---------------------------------------------------------------------------
    async def get_user_role_in_workspace(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> str:
        """
        Queries the user's role inside the workspace.
        """
        res = await self.db.execute(
            select(WorkspaceMember, Role)
            .join(Role, Role.id == WorkspaceMember.role_id)
            .where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id
            )
        )
        row = res.first()
        if not row:
            # Check if resource is shared with user
            return "viewer"  # Default fallback or viewer
        return row[1].name

    async def verify_permission(self, workspace_id: uuid.UUID, user_id: uuid.UUID, required_action: str) -> bool:
        """
        Verifies if user has permission to execute action.
        Actions maps:
        - 'write': Owner, Administrator, Editor
        - 'comment': Owner, Administrator, Editor, Commenter, Reviewer
        - 'approve': Owner, Administrator, Reviewer
        - 'read': Owner, Administrator, Editor, Reviewer, Commenter, Viewer
        """
        role = await self.get_user_role_in_workspace(workspace_id, user_id)
        
        # Check Custom Roles capability extension point:
        # Custom roles would be loaded here. If role has permission mapping in DB, resolve.
        # We can implement a clean mapping dict:
        permissions_matrix = {
            "owner": {"read", "comment", "write", "approve", "admin"},
            "administrator": {"read", "comment", "write", "approve", "admin"},
            "editor": {"read", "comment", "write"},
            "reviewer": {"read", "comment", "approve"},
            "commenter": {"read", "comment"},
            "viewer": {"read"}
        }
        
        allowed_actions = permissions_matrix.get(role.lower(), {"read"})
        return required_action in allowed_actions

    # ---------------------------------------------------------------------------
    # Team Workspace & Invites Management
    # ---------------------------------------------------------------------------
    async def invite_workspace_member(
        self, workspace_id: uuid.UUID, inviter_id: uuid.UUID, email: str, role_name: str
    ) -> Dict[str, Any]:
        # Validate inviter is owner/admin
        if not await self.verify_permission(workspace_id, inviter_id, "admin"):
            raise HTTPException(status_code=403, detail="Admin permissions required to send invitations")

        # Mock generating email token
        token = str(uuid.uuid4())
        
        # We'll save the invitation details in collaboration metadata or event logs
        metadata = {
            "email": email,
            "role": role_name,
            "token": token,
            "invited_by": str(inviter_id)
        }
        
        await self.log_collaboration_event(
            workspace_id=workspace_id,
            resource_type="workspace",
            resource_id=str(workspace_id),
            event_type="membership_invite",
            user_id=inviter_id,
            metadata=metadata
        )
        return {"status": "success", "invite_token": token, "email": email}

    # ---------------------------------------------------------------------------
    # Resource Sharing Manager
    # ---------------------------------------------------------------------------
    async def share_resource(
        self,
        workspace_id: uuid.UUID,
        resource_type: str,
        resource_id: str,
        shared_by: uuid.UUID,
        access_level: str,
        visibility: str
    ) -> SharedResource:
        # Must have write access to share
        if not await self.verify_permission(workspace_id, shared_by, "write"):
            raise HTTPException(status_code=403, detail="Write permissions required to share resource")

        # Query existing share configuration
        stmt = select(SharedResource).where(
            and_(
                SharedResource.workspace_id == workspace_id,
                SharedResource.resource_type == resource_type,
                SharedResource.resource_id == resource_id
            )
        )
        res = await self.db.execute(stmt)
        shared = res.scalars().first()

        if shared:
            shared.access_level = access_level
            shared.visibility = visibility
            shared.shared_by = shared_by
        else:
            shared = SharedResource(
                workspace_id=workspace_id,
                resource_type=resource_type,
                resource_id=resource_id,
                shared_by=shared_by,
                access_level=access_level,
                visibility=visibility,
                created_at=datetime.now(timezone.utc)
            )
            self.db.add(shared)

        await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            event_type="resource_shared",
            user_id=shared_by,
            metadata={"access_level": access_level, "visibility": visibility}
        )
        return shared

    # ---------------------------------------------------------------------------
    # Comments & Threaded Discussions Manager
    # ---------------------------------------------------------------------------
    async def create_comment(
        self,
        workspace_id: uuid.UUID,
        resource_type: str,
        resource_id: str,
        user_id: uuid.UUID,
        content: str,
        parent_id: Optional[uuid.UUID] = None,
        annotations_meta: Optional[Dict[str, Any]] = None
    ) -> CollaborationComment:
        if not await self.verify_permission(workspace_id, user_id, "comment"):
            raise HTTPException(status_code=403, detail="Comment permissions required in this workspace")

        comment = CollaborationComment(
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            user_id=user_id,
            content=content,
            parent_id=parent_id,
            additional_metadata=annotations_meta,
            created_at=datetime.now(timezone.utc)
        )
        self.db.add(comment)
        await self.db.flush()

        # Log event (event-driven architecture model)
        await self.log_collaboration_event(
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            event_type="comment_create",
            user_id=user_id,
            metadata={"comment_id": str(comment.id), "parent_id": str(parent_id) if parent_id else None}
        )
        return comment

    async def get_comments_tree(
        self, workspace_id: uuid.UUID, resource_type: str, resource_id: str
    ) -> List[Dict[str, Any]]:
        # Read items
        stmt = (
            select(CollaborationComment, User)
            .join(User, User.id == CollaborationComment.user_id)
            .where(
                and_(
                    CollaborationComment.workspace_id == workspace_id,
                    CollaborationComment.resource_type == resource_type,
                    CollaborationComment.resource_id == resource_id,
                    CollaborationComment.is_deleted == False
                )
            )
            .order_by(CollaborationComment.created_at.asc())
        )
        res = await self.db.execute(stmt)
        rows = res.all()

        comments_list = []
        for comment, user in rows:
            comments_list.append({
                "id": comment.id,
                "parent_id": comment.parent_id,
                "content": comment.content,
                "is_resolved": comment.is_resolved,
                "is_pinned": comment.is_pinned,
                "created_at": comment.created_at,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "display_name": user.display_name,
                    "avatar_url": user.avatar_url
                },
                "metadata": comment.additional_metadata or {}
            })

        # Arrange into hierarchical tree
        roots = []
        by_id = {}
        for c in comments_list:
            c["replies"] = []
            by_id[str(c["id"])] = c

        for c in comments_list:
            p_id = str(c["parent_id"]) if c["parent_id"] else None
            if p_id and p_id in by_id:
                by_id[p_id]["replies"].append(c)
            else:
                roots.append(c)

        return roots

    async def pin_comment(self, comment_id: uuid.UUID, user_id: uuid.UUID, is_pinned: bool = True) -> CollaborationComment:
        stmt = select(CollaborationComment).where(CollaborationComment.id == comment_id)
        res = await self.db.execute(stmt)
        comment = res.scalars().first()
        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")

        # Must have write capability to pin
        if not await self.verify_permission(comment.workspace_id, user_id, "write"):
            raise HTTPException(status_code=403, detail="Permissions error to pin action")

        comment.is_pinned = is_pinned
        await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=comment.workspace_id,
            resource_type=comment.resource_type,
            resource_id=comment.resource_id,
            event_type="comment_pin",
            user_id=user_id,
            metadata={"comment_id": str(comment.id), "is_pinned": is_pinned}
        )
        return comment

    async def resolve_comment(self, comment_id: uuid.UUID, user_id: uuid.UUID, is_resolved: bool = True) -> CollaborationComment:
        stmt = select(CollaborationComment).where(CollaborationComment.id == comment_id)
        res = await self.db.execute(stmt)
        comment = res.scalars().first()
        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")

        # Must have comment capability to resolve
        if not await self.verify_permission(comment.workspace_id, user_id, "comment"):
            raise HTTPException(status_code=403, detail="Permissions error to resolve")

        comment.is_resolved = is_resolved
        await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=comment.workspace_id,
            resource_type=comment.resource_type,
            resource_id=comment.resource_id,
            event_type="comment_resolve",
            user_id=user_id,
            metadata={"comment_id": str(comment.id), "is_resolved": is_resolved}
        )
        return comment

    # ---------------------------------------------------------------------------
    # Review Workflows & Approvals Manager
    # ---------------------------------------------------------------------------
    async def get_or_create_workflow(
        self, workspace_id: uuid.UUID, resource_type: str, resource_id: str, user_id: uuid.UUID, initial_version: str = "1.0"
    ) -> ReviewWorkflow:
        stmt = select(ReviewWorkflow).where(
            and_(
                ReviewWorkflow.workspace_id == workspace_id,
                ReviewWorkflow.resource_type == resource_type,
                ReviewWorkflow.resource_id == resource_id
            )
        )
        res = await self.db.execute(stmt)
        wf = res.scalars().first()

        if not wf:
            wf = ReviewWorkflow(
                workspace_id=workspace_id,
                resource_type=resource_type,
                resource_id=resource_id,
                status="draft",
                current_version=initial_version,
                created_by=user_id,
                created_at=datetime.now(timezone.utc)
            )
            self.db.add(wf)
            await self.db.flush()
        return wf

    async def submit_for_review(
        self, workspace_id: uuid.UUID, resource_type: str, resource_id: str, requester_id: uuid.UUID, reviewer_ids: List[uuid.UUID]
    ) -> ReviewWorkflow:
        if not await self.verify_permission(workspace_id, requester_id, "write"):
            raise HTTPException(status_code=403, detail="Write permissions required to submit items for review")

        wf = await self.get_or_create_workflow(workspace_id, resource_type, resource_id, requester_id)
        
        # Transition state
        wf.status = "in_review"
        wf.version_count += 1
        wf.current_version = f"1.{wf.version_count}"
        
        # Clear old approvals and assign new ones
        await self.db.execute(
            update(ResourceApproval)
            .where(ResourceApproval.workflow_id == wf.id)
            .values(status="pending", comments=None, decided_at=None)
        )
        
        # Check matching approvers
        for r_id in reviewer_ids:
            # Check if approval item exists
            stmt = select(ResourceApproval).where(
                and_(
                    ResourceApproval.workflow_id == wf.id,
                    ResourceApproval.approver_id == r_id
                )
            )
            res = await self.db.execute(stmt)
            appr = res.scalars().first()
            if not appr:
                appr = ResourceApproval(
                    workflow_id=wf.id,
                    approver_id=r_id,
                    status="pending",
                    created_at=datetime.now(timezone.utc)
                )
                self.db.add(appr)

        await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=workspace_id,
            resource_type=resource_type,
            resource_id=resource_id,
            event_type="approval_submit",
            user_id=requester_id,
            previous_version=f"1.{wf.version_count-1}",
            new_version=wf.current_version,
            metadata={"status": "in_review", "reviewers": [str(rid) for rid in reviewer_ids]}
        )
        return wf

    async def cast_approval_decision(
        self, workflow_id: uuid.UUID, approver_id: uuid.UUID, status: str, comments: Optional[str] = None
    ) -> ResourceApproval:
        """
        Record decision. If status parameter is approved or rejected:
        - update ResourceApproval status
        - check if overall Workflow needs to transition
        """
        if status not in ("approved", "rejected"):
            raise HTTPException(status_code=400, detail="Invalid decision value")

        stmt = select(ResourceApproval).where(
            and_(
                ResourceApproval.workflow_id == workflow_id,
                ResourceApproval.approver_id == approver_id
            )
        )
        res = await self.db.execute(stmt)
        approval = res.scalars().first()
        if not approval:
            raise HTTPException(status_code=403, detail="User is not authorized reviewer for this workflow")

        approval.status = status
        approval.comments = comments
        approval.decided_at = datetime.utcnow()
        await self.db.flush()

        # Query all approvals for verification
        wf_res = await self.db.execute(
            select(ReviewWorkflow).where(ReviewWorkflow.id == workflow_id)
        )
        wf = wf_res.scalars().first()

        # Fetch sister approvals
        appr_stmt = select(ResourceApproval).where(ResourceApproval.workflow_id == workflow_id)
        appri_res = await self.db.execute(appr_stmt)
        sister_approvals = appri_res.scalars().all()

        overall_status = "in_review"
        if status == "rejected":
            overall_status = "rejected"
        else:
            # We check if all are approved
            if all(sa.status == "approved" for sa in sister_approvals):
                overall_status = "approved"

        if overall_status != wf.status:
            wf.status = overall_status
            await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=wf.workspace_id,
            resource_type=wf.resource_type,
            resource_id=wf.resource_id,
            event_type=f"workflow_{overall_status}",
            user_id=approver_id,
            new_version=wf.current_version,
            metadata={"decision": status, "comments": comments}
        )
        return approval

    # ---------------------------------------------------------------------------
    # Activity Feed & Audit Trail
    # ---------------------------------------------------------------------------
    async def get_activity_feed(self, workspace_id: uuid.UUID, limit: int = 50) -> List[Dict[str, Any]]:
        stmt = (
            select(CollaborationEvent, User)
            .outerjoin(User, User.id == CollaborationEvent.user_id)
            .where(CollaborationEvent.workspace_id == workspace_id)
            .order_by(desc(CollaborationEvent.created_at))
            .limit(limit)
        )
        res = await self.db.execute(stmt)
        rows = res.all()
        return [
            {
                "id": str(event.id),
                "resource_type": event.resource_type,
                "resource_id": event.resource_id,
                "event_type": event.event_type,
                "timestamp": event.created_at.isoformat(),
                "previous_version": event.previous_version,
                "new_version": event.new_version,
                "metadata": event.additional_metadata or {},
                "user": {
                    "id": str(user.id) if user else None,
                    "username": user.username if user else "System",
                    "display_name": user.display_name if user else "System"
                } if user else None
            }
            for event, user in rows
        ]

    # ---------------------------------------------------------------------------
    # Knowledge Library Repository
    # ---------------------------------------------------------------------------
    async def create_knowledge_item(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        title: str,
        content: str,
        category: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> KnowledgeItem:
        if not await self.verify_permission(workspace_id, user_id, "write"):
            raise HTTPException(status_code=403, detail="Write permissions required to contribute to Knowledge Library")

        k_item = KnowledgeItem(
            workspace_id=workspace_id,
            title=title,
            content=content,
            category=category,
            created_by=user_id,
            additional_metadata=metadata,
            created_at=datetime.now(timezone.utc)
        )
        self.db.add(k_item)
        await self.db.flush()

        await self.log_collaboration_event(
            workspace_id=workspace_id,
            resource_type="knowledge_item",
            resource_id=str(k_item.id),
            event_type="knowledge_publish",
            user_id=user_id,
            metadata={"title": title, "category": category}
        )
        return k_item

    async def list_knowledge_items(self, workspace_id: uuid.UUID, category: Optional[str] = None) -> List[Dict[str, Any]]:
        query = select(KnowledgeItem, User).join(User, User.id == KnowledgeItem.created_by).where(
            and_(
                KnowledgeItem.workspace_id == workspace_id,
                KnowledgeItem.is_deleted == False
            )
        )
        if category:
            query = query.where(KnowledgeItem.category == category)
        
        query = query.order_by(desc(KnowledgeItem.created_at))
        res = await self.db.execute(query)
        rows = res.all()
        return [
            {
                "id": str(ki.id),
                "title": ki.title,
                "content": ki.content,
                "category": ki.category,
                "created_at": ki.created_at.isoformat(),
                "metadata": ki.additional_metadata or {},
                "creator": {
                    "id": str(user.id),
                    "username": user.username,
                    "display_name": user.display_name
                }
            }
            for ki, user in rows
        ]

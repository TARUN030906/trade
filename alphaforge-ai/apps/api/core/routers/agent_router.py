import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.models.ai_agent import AgentExecutionSnapshot, AgentTask, AgentRegistryRecord, HumanApprovalRequest
from core.services.agents.orchestrator import AgentOrchestrator, AgentRegistryService, HumanApprovalService, AgentMemoryManager

router = APIRouter(prefix="/api/agents", tags=["AI Multi-Agent platform"])

# Request / Response Schemas
class OrchestrateRequest(BaseModel):
    objective: str = Field(..., example="Build a risk-parity portfolio from tech stocks")
    input_context: Dict[str, Any] = Field(default_factory=dict)
    require_approval: bool = Field(default=False)

class ApprovalActionRequest(BaseModel):
    approve: bool
    comments: Optional[str] = None

class TaskStatusResponse(BaseModel):
    task_id: uuid.UUID
    objective: str
    status: str
    assigned_agent_id: Optional[str]
    subtasks: List[Dict[str, Any]]
    output_result: Optional[Dict[str, Any]]

# Endpoints
@router.get("")
async def list_registered_agents():
    """Retrieve metadata about all active specialized financial agents."""
    agents = AgentRegistryService.list_agents()
    return [
        {
            "agent_id": a.agent_id,
            "agent_name": a.agent_name,
            "version": a.version,
            "capabilities": a.get_capabilities()
        }
        for a in agents
    ]

@router.post("/orchestrate")
async def trigger_agent_collaboration(
    payload: OrchestrateRequest,
    db: AsyncSession = Depends(get_db)
):
    """Trigger the multi-agent task planner DAG and execute cooperative flows."""
    try:
        task, snaps = await AgentOrchestrator.orchestrate_collaborative_workflow(
            db=db,
            objective=payload.objective,
            input_context=payload.input_context,
            require_approval=payload.require_approval
        )
        await db.commit()
        return {
            "task_id": task.id,
            "status": task.status,
            "snapshots_count": len(snaps)
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Orchestration failure: {str(e)}")

@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_details(
    task_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Fetch task status, dependency models, and output logs details."""
    # Load parent task
    parent_stmt = select(AgentTask).where(AgentTask.id == task_id)
    parent_res = await db.execute(parent_stmt)
    parent_task = parent_res.scalars().first()
    if not parent_task:
        raise HTTPException(status_code=404, detail="Task record not found")
        
    # Load subtasks
    subs_stmt = select(AgentTask).where(AgentTask.parent_id == task_id)
    subs_res = await db.execute(subs_stmt)
    subtasks_list = subs_res.scalars().all()
    
    return TaskStatusResponse(
        task_id=parent_task.id,
        objective=parent_task.objective,
        status=parent_task.status,
        assigned_agent_id=parent_task.assigned_agent_id,
        output_result=parent_task.output_result,
        subtasks=[
            {
                "task_id": sub.id,
                "objective": sub.objective,
                "status": sub.status,
                "assigned_agent_id": sub.assigned_agent_id,
                "dependencies": sub.dependencies,
                "output_result": sub.output_result
            }
            for sub in subtasks_list
        ]
    )

@router.get("/snapshots/{snapshot_id}")
async def get_execution_snapshot_audit(
    snapshot_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve immutable audit configurations for a single agent execution step."""
    stmt = select(AgentExecutionSnapshot).where(AgentExecutionSnapshot.id == snapshot_id)
    res = await db.execute(stmt)
    snap = res.scalars().first()
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot not found")
        
    return {
        "snapshot_id": snap.id,
        "parent_task_id": snap.parent_task_id,
        "agent_id": snap.agent_id,
        "agent_version": snap.agent_version,
        "assigned_objective": snap.assigned_objective,
        "input_context": snap.input_context,
        "retrieved_knowledge_sources": snap.retrieved_knowledge_sources,
        "tools_invoked": snap.tools_invoked,
        "memory_references": snap.memory_references,
        "reasoning_summary": snap.reasoning_summary,
        "confidence_score": snap.confidence_score,
        "policy_validation_result": snap.policy_validation_result,
        "risk_assessment": snap.risk_assessment,
        "execution_duration_ms": snap.execution_duration_ms,
        "resource_usage": snap.resource_usage,
        "human_approval_state": snap.human_approval_state,
        "final_outcome": snap.final_outcome,
        "timestamp": snap.timestamp.isoformat()
    }

@router.get("/approvals")
async def list_pending_approvals(
    status: str = Query("pending", description="Filter by pending, approved, or rejected"),
    db: AsyncSession = Depends(get_db)
):
    """Fetch human approval requests queue."""
    stmt = select(HumanApprovalRequest).where(HumanApprovalRequest.status == status)
    res = await db.execute(stmt)
    records = res.scalars().all()
    
    return [
        {
            "request_id": r.id,
            "snapshot_id": r.snapshot_id,
            "escalated_by_agent_id": r.escalated_by_agent_id,
            "action_type": r.action_type,
            "action_details": r.action_details,
            "risk_level": r.risk_level,
            "status": r.status,
            "reviewer_comments": r.reviewer_comments,
            "reviewed_at": r.reviewed_at.isoformat() if r.reviewed_at else None
        }
        for r in records
    ]

@router.post("/approvals/{request_id}/action")
async def execute_approval_action(
    request_id: uuid.UUID,
    payload: ApprovalActionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Review and submit approval decisions on gated activities."""
    stmt = select(HumanApprovalRequest).where(HumanApprovalRequest.id == request_id)
    res = await db.execute(stmt)
    req = res.scalars().first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
        
    req.status = "approved" if payload.approve else "rejected"
    req.reviewer_comments = payload.comments
    req.reviewed_at = datetime.now(timezone.utc)
    
    # If linked to a snapshot, update the snapshot approval status
    if req.snapshot_id:
        update_stmt = (
            update(AgentExecutionSnapshot)
            .where(AgentExecutionSnapshot.id == req.snapshot_id)
            .values(human_approval_state="approved" if payload.approve else "rejected")
        )
        await db.execute(update_stmt)
        
    await db.commit()
    return {"status": "success", "resolved_state": req.status}

@router.get("/memory")
async def browse_agent_memory(
    agent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve session memories and active system context maps."""
    mems = await AgentMemoryManager.fetch_memory_references(agent_id, {})
    return mems

import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from core.database.session import get_db
from core.models.workflow import WorkflowDefinition, WorkflowDeployment, WorkflowExecutionSnapshot
from core.services.workflow_engine import WorkflowRuntime, WorkflowSimulator, AutomationMetricsEngine

router = APIRouter(prefix="/workflow", tags=["workflow-studio"])

# Pydantic payloads
class SearchDefinitionRequest(BaseModel):
    name: str
    version: str = "1.0.0"
    steps: List[Dict[str, Any]]
    description: Optional[str] = None

class PromotionRequest(BaseModel):
    workflow_id: str
    version: str
    environment: str = "PRODUCTION"

class WorkflowRunRequest(BaseModel):
    workflow_id: str
    trigger_type: str = "MANUAL"
    payload: Dict[str, Any] = {}

class ApprovalStatusUpdate(BaseModel):
    execution_id: str
    gate_name: str
    approved: bool
    decided_by: str

class SimulationRequest(BaseModel):
    definition: Dict[str, Any]
    fail_rate: float = 0.05
    inject_bottleneck: bool = False

# 1. Definition Registry
@router.post("/definitions")
async def create_workflow_definition(payload: SearchDefinitionRequest, db: AsyncSession = Depends(get_db)):
    try:
        definition = WorkflowDefinition(
            name=payload.name,
            version=payload.version,
            description=payload.description,
            status="DRAFT",
            definition_json={"steps": payload.steps},
            is_active=True
        )
        db.add(definition)
        await db.commit()
        await db.refresh(definition)
        return {"status": "success", "workflow_id": str(definition.id), "version": definition.version}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/definitions")
async def list_workflow_definitions(db: AsyncSession = Depends(get_db)):
    stmt = select(WorkflowDefinition)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "workflow_id": str(i.id),
        "name": i.name,
        "version": i.version,
        "description": i.description,
        "status": i.status
    } for i in items]

# 2. Promotion deployment manager
@router.post("/deployments")
async def promote_deployment(payload: PromotionRequest, db: AsyncSession = Depends(get_db)):
    try:
        wf_uuid = uuid.UUID(payload.workflow_id)
        # Verify definition exists
        stmt = select(WorkflowDefinition).where(WorkflowDefinition.id == wf_uuid)
        res = await db.execute(stmt)
        definition = res.scalar_one_or_none()
        if not definition:
            raise HTTPException(status_code=404, detail="Workflow definition not found")
        
        # Promote definition status
        definition.status = "ACTIVE"
        
        deployment = WorkflowDeployment(
            workflow_id=payload.workflow_id,
            version=payload.version,
            environment=payload.environment,
            status="SUCCESS",
            deployed_by="SYSTEM_USER"
        )
        db.add(deployment)
        await db.commit()
        await db.refresh(deployment)
        return {
            "status": "success",
            "deployment_id": str(deployment.id),
            "workflow_id": payload.workflow_id,
            "environment": payload.environment
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 3. Dynamic Workflow runtime execution
@router.post("/run")
async def trigger_workflow_execution(payload: WorkflowRunRequest, db: AsyncSession = Depends(get_db)):
    try:
        wf_uuid = uuid.UUID(payload.workflow_id)
        stmt = select(WorkflowDefinition).where(WorkflowDefinition.id == wf_uuid)
        res = await db.execute(stmt)
        definition = res.scalar_one_or_none()
        if not definition:
            raise HTTPException(status_code=404, detail="Active workflow definition mapping not found")

        # Run process
        run_res = await WorkflowRuntime.run_workflow(
            definition={
                "workflow_id": str(definition.id),
                "steps": definition.definition_json.get("steps", []),
                "variables": {}
            },
            trigger_payload=payload.payload
        )

        # Write immutable execution snapshot
        snapshot = WorkflowExecutionSnapshot(
            workflow_id=str(definition.id),
            version=definition.version,
            execution_id=str(uuid.uuid4()),
            trigger_type=payload.trigger_type,
            trigger_payload=payload.payload,
            current_state=run_res["current_state"],
            step_history=run_res["step_history"],
            input_variables=payload.payload,
            output_variables=run_res["variables"],
            failure_reason=run_res["failure_reason"],
            execution_metrics=run_res["metrics"],
            started_timestamp=run_res["started_timestamp"],
            completed_timestamp=run_res["completed_timestamp"]
        )

        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)

        return {
            "status": "success",
            "execution_id": snapshot.execution_id,
            "current_state": snapshot.current_state,
            "metrics": snapshot.execution_metrics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 4. Human Task Approval Updates
@router.post("/approvals")
async def update_approval_status(payload: ApprovalStatusUpdate, db: AsyncSession = Depends(get_db)):
    try:
        stmt = select(WorkflowExecutionSnapshot).where(WorkflowExecutionSnapshot.execution_id == payload.execution_id)
        res = await db.execute(stmt)
        snapshot = res.scalar_one_or_none()
        if not snapshot:
            raise HTTPException(status_code=404, detail="Execution snapshot not found")

        snapshot.approval_state = {
            "gate_name": payload.gate_name,
            "approved": payload.approved,
            "decided_by": payload.decided_by,
            "decided_at": datetime.now(timezone.utc).isoformat()
        }
        
        # If rejected, mark execution failed
        if not payload.approved:
            snapshot.current_state = "FAILED"
            snapshot.failure_reason = f"Rejected at gate: {payload.gate_name}"
        
        db.add(snapshot)
        await db.commit()
        return {"status": "success", "message": f"Gate '{payload.gate_name}' finalized to {payload.approved}"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 5. Process Simulations dry runs
@router.post("/simulations")
async def run_dry_run_simulation(payload: SimulationRequest):
    try:
        sim_res = WorkflowSimulator.simulate_execution(
            definition=payload.definition,
            fail_rate=payload.fail_rate,
            inject_bottleneck=payload.inject_bottleneck
        )
        return {"status": "success", "simulation": sim_res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 6. Savings and optimization metrics summaries
@router.get("/metrics")
async def retrieve_metrics_analytics(db: AsyncSession = Depends(get_db)):
    stmt = select(WorkflowExecutionSnapshot)
    res = await db.execute(stmt)
    snapshots = res.scalars().all()
    metrics = AutomationMetricsEngine.calculate_metrics(snapshots)
    return {"status": "success", "metrics": metrics}

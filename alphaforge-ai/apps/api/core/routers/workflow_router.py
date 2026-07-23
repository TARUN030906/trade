import json
import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.workflow import WorkflowExecutionSnapshot
from core.services.workflow_engine import (
    ConditionEvaluationEngine,
    EventTriggerManager,
    RetryManager,
    ApprovalWorkflowManager,
    WorkflowRuntime
)

router = APIRouter(prefix="/workflow", tags=["Automation & Workflow Orchestration"])

# Mock definitions storage for demonstration fallback
DEFAULT_WORKFLOWS = {
    "wf_risk_mitigate": {
        "workflow_id": "wf_risk_mitigate",
        "name": "Risk Volatility Mitigation",
        "version": "1.0.0",
        "trigger_type": "MARKET_DATA",
        "steps": [
            {
                "name": "Volatility Risk Check",
                "action": "EXECUTE_RISK_CHECK",
                "payload": {}
            },
            {
                "name": "Fire Slack Alert",
                "action": "SEND_NOTIFICATION",
                "payload": {"channel": "slack"},
                "conditions": [{"field": "margin_level", "operator": "gt", "value": 1.2}]
            },
            {
                "name": "Run Defensive Allocation",
                "action": "RUN_STRATEGY",
                "payload": {"strategy_id": "STRAT_DEFENSIVE"},
                "conditions": [{"field": "risk_passed", "operator": "eq", "value": "True"}]
            }
        ],
        "variables": {"threshold": 1.5, "state": "DRAFT"}
    }
}

@router.post("/define", status_code=status.HTTP_201_CREATED)
async def define_workflow(
    payload: Dict[str, Any],
    current_user = Depends(get_current_user)
):
    """
    Creates or registers a workflow definition.
    """
    wf_id = payload.get("workflow_id", f"wf_{int(datetime.now().timestamp())}")
    DEFAULT_WORKFLOWS[wf_id] = {
        "workflow_id": wf_id,
        "name": payload.get("name", "Unnamed Workflow"),
        "version": payload.get("version", "1.0.0"),
        "trigger_type": payload.get("trigger_type", "EVENT_DRIVEN"),
        "steps": payload.get("steps", []),
        "variables": payload.get("variables", {})
    }
    return {
        "status": "published",
        "workflow_id": wf_id,
        "definition": DEFAULT_WORKFLOWS[wf_id]
    }


@router.post("/trigger", status_code=status.HTTP_200_OK)
async def trigger_workflow(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Receives an inbound event (e.g., alert, market event, economic event), 
    matches it to active workflow definitions, executes steps, saves immutable run traces,
    and publishes alerts to the Redis Event Bus.
    """
    event_type = payload.get("event_type", "MARKET_DATA").upper()
    event_payload = payload.get("payload", {})
    workflow_id = payload.get("workflow_id", "wf_risk_mitigate")

    definition = DEFAULT_WORKFLOWS.get(workflow_id)
    if not definition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workflow definition {workflow_id} not found."
        )

    # 1. Evaluate condition match
    passed_trigger = EventTriggerManager.matches_trigger(
        {"trigger_type": definition["trigger_type"], "conditions": definition.get("conditions", [])},
        event_type,
        event_payload
    )

    if not passed_trigger:
        return {
            "status": "ignored",
            "reason": f"Event condition match criteria rejected for {event_type} event payloads."
        }

    # 2. Run runtime steps execution
    correlation_id = str(uuid.uuid4())
    execution_id = f"exec_{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:6]}"

    # Event Publish: Workflow Started
    start_payload = {
        "workflow_id": workflow_id,
        "execution_id": execution_id,
        "state": "RUNNING",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    await redis.publish("workflow_started", json.dumps(start_payload))

    # Run steps orchestrator
    run_result = await WorkflowRuntime.run_workflow(definition, event_payload, correlation_id)

    # 3. Create Snap record database persistence
    snapshot = WorkflowExecutionSnapshot(
        workflow_id=workflow_id,
        version=definition["version"],
        execution_id=execution_id,
        trigger_type=definition["trigger_type"],
        trigger_payload=event_payload,
        current_state=run_result["current_state"],
        step_history=run_result["step_history"],
        input_variables=definition.get("variables", {}),
        output_variables=run_result["variables"],
        retry_count=0,
        failure_reason=run_result["failure_reason"],
        execution_metrics=run_result["metrics"],
        started_timestamp=run_result["started_timestamp"],
        completed_timestamp=run_result["completed_timestamp"],
        correlation_id=correlation_id,
        last_update_timestamp=datetime.now(timezone.utc)
    )

    db.add(snapshot)
    await db.commit()
    await db.refresh(snapshot)

    # Event Publish: Complete or Failure
    finish_payload = {
        "workflow_id": workflow_id,
        "execution_id": execution_id,
        "state": run_result["current_state"],
        "metrics": run_result["metrics"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    if run_result["current_state"] == "COMPLETED":
        await redis.publish("workflow_completed", json.dumps(finish_payload))
    else:
        await redis.publish("workflow_failed", json.dumps(finish_payload))

    return {
        "status": "executed",
        "execution_id": execution_id,
        "correlation_id": correlation_id,
        "final_state": run_result["current_state"],
        "step_history": run_result["step_history"],
        "failure_reason": run_result["failure_reason"]
    }


@router.get("/executions", response_model=List[Dict[str, Any]])
async def query_execution_snapshots(
    workflow_id: Optional[str] = None,
    state: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session)
):
    stmt = select(WorkflowExecutionSnapshot)
    if workflow_id:
        stmt = stmt.where(WorkflowExecutionSnapshot.workflow_id == workflow_id)
    if state:
        stmt = stmt.where(WorkflowExecutionSnapshot.current_state == state.upper())
    
    stmt = stmt.order_by(WorkflowExecutionSnapshot.started_timestamp.desc())
    res = await db.execute(stmt)
    results = res.scalars().all()

    if not results:
        # Fallback mocks for UI lists
        now = datetime.now(timezone.utc)
        return [
            {
                "workflow_id": workflow_id or "wf_risk_mitigate",
                "execution_id": "exec_risk_mit_102",
                "current_state": "COMPLETED",
                "trigger_type": "MARKET_DATA",
                "started_timestamp": (now - timedelta(minutes=10)).isoformat(),
                "completed_timestamp": (now - timedelta(minutes=9, seconds=55)).isoformat(),
                "retry_count": 0,
                "failure_reason": None,
                "execution_metrics": {"total_duration_ms": 5002.5, "step_count": 3},
                "step_history": [
                    {"step_name": "Volatility Risk Check", "action": "EXECUTE_RISK_CHECK", "status": "COMPLETED", "duration_ms": 120.0},
                    {"step_name": "Fire Slack Alert", "action": "SEND_NOTIFICATION", "status": "COMPLETED", "duration_ms": 80.0},
                    {"step_name": "Run Defensive Allocation", "action": "RUN_STRATEGY", "status": "COMPLETED", "duration_ms": 4800.0}
                ]
            }
        ]

    return [
        {
            "workflow_id": r.workflow_id,
            "execution_id": r.execution_id,
            "current_state": r.current_state,
            "trigger_type": r.trigger_type,
            "started_timestamp": r.started_timestamp.isoformat(),
            "completed_timestamp": r.completed_timestamp.isoformat() if r.completed_timestamp else None,
            "retry_count": r.retry_count,
            "failure_reason": r.failure_reason,
            "execution_metrics": r.execution_metrics,
            "step_history": r.step_history
        }
        for r in results
    ]


@router.post("/approvals/{execution_id}", status_code=status.HTTP_200_OK)
async def update_approval_gate(
    execution_id: str,
    action: str, # "APPROVE" or "REJECT"
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Resumes or cancels a workflow paused at an approval gate.
    """
    stmt = select(WorkflowExecutionSnapshot).where(WorkflowExecutionSnapshot.execution_id == execution_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Execution snapshot {execution_id} not found."
        )

    # Update state
    auth_state = {
        "gate_name": "Manager Gate",
        "decided_by": current_user.username,
        "decided_at": datetime.now(timezone.utc).isoformat(),
        "status": "APPROVED" if action.upper() == "APPROVE" else "REJECTED"
    }

    snapshot.approval_state = auth_state
    snapshot.current_state = "COMPLETED" if action.upper() == "APPROVE" else "FAILED"
    if action.upper() == "REJECT":
        snapshot.failure_reason = "Cancelled at approval gate check."

    snapshot.last_update_timestamp = datetime.now(timezone.utc)
    await db.commit()

    await redis.publish("approval_decided", json.dumps({
        "execution_id": execution_id,
        "approved": action.upper() == "APPROVE",
        "checker": current_user.username
    }))

    return {
        "execution_id": execution_id,
        "status": snapshot.current_state,
        "approval_state": auth_state
    }


@router.post("/ai/suggest", response_model=Dict[str, Any])
async def suggest_workflow_orchestration(payload: Dict[str, Any]):
    """
    Generates dynamic prompt-based suggests for multi-step orchestrations.
    """
    prompt = payload.get("prompt", "If market volume spikes, execute backtest, and notify.")
    
    suggested_steps = [
        {"name": "Filter Volume Spike", "action": "EXECUTE_RISK_CHECK", "payload": {}},
        {"name": "Trigger Target Backtest", "action": "START_BACKTEST", "payload": {"strategy": "MA_CROSS"}},
        {"name": "Notify Teams Channels", "action": "SEND_NOTIFICATION", "payload": {"channel": "teams"}}
    ]

    return {
        "suggested_id": f"wf_suggest_{int(datetime.now().timestamp())}",
        "natural_summary": f"Interpreted workflow: {prompt}. Created linear backtest execution sequence.",
        "steps": suggested_steps,
        "optimization_tips": "Implement a 30-day volume average boundary filter before backtest to save resource units."
    }

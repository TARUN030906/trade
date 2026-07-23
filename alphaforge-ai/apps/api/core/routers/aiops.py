import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel

from core.database.session import get_db
from core.models.aiops import (
    AIOpsIncident,
    AIOpsRemediationPolicy,
    AIOpsMaintenancePeriod,
    AIOpsOperationalIntelligenceSnapshot
)
from core.services.aiops.predictive_failure import PredictiveFailureEngine
from core.services.aiops.root_cause import RootCauseAnalysisEngine
from core.services.aiops.self_healing import SelfHealingOrchestrator
from core.services.aiops.capacity_optimizer import CapacityOptimizationEngine
from core.services.aiops.maintenance_scheduler import MaintenanceScheduler
from core.services.aiops.learning_engine import OperationalLearningEngine

router = APIRouter(prefix="/aiops", tags=["aiops-platform"])

# Pydantic schemas
class TelemetryPayload(BaseModel):
    service_id: str
    metrics: Dict[str, Any]
    active_alerts: List[Dict[str, Any]] = []

class IncidentCreatePayload(BaseModel):
    service_id: str
    severity: str
    summary: str
    alerts_log: List[Dict[str, Any]] = []

class PolicyCreatePayload(BaseModel):
    name: str
    action_type: str
    conditions: Dict[str, Any] = {}
    auto_execute: bool = False
    approvals_required: bool = True

class MaintenanceCreatePayload(BaseModel):
    description: str
    target_service: str
    scheduled_time: Optional[datetime] = None

class FeedbackPayload(BaseModel):
    snapshot_id: str
    feedback: str

# 1. Telemetry Ingestion, Predictive Diagnostics and Self-Healing Pipeline
@router.post("/telemetry")
async def ingest_telemetry(payload: TelemetryPayload, db: AsyncSession = Depends(get_db)):
    try:
        metrics = payload.metrics
        alerts = payload.active_alerts
        service_id = payload.service_id

        # 1. Run predictions
        fail_pred = PredictiveFailureEngine.predict_failure(metrics)
        deg_pred = PredictiveFailureEngine.detect_degradation(metrics)
        cap_pred = PredictiveFailureEngine.forecast_capacity(metrics)
        exh_pred = PredictiveFailureEngine.predict_exhaustion(metrics)

        # 2. Diagnose root causes
        diagnosis = RootCauseAnalysisEngine.analyze_incident(alerts)
        
        # 3. Create active incident DB record if failure predicted or alerts present
        incident_id = None
        if fail_pred["failure_predicted"] or len(alerts) > 0:
            incident = AIOpsIncident(
                service_id=service_id,
                severity="CRITICAL" if fail_pred["failure_predicted"] else "WARNING",
                status="DIAGNOSING",
                summary=f"Automated alert diagnostics on {service_id}",
                alerts_log=alerts
            )
            db.add(incident)
            await db.commit()
            await db.refresh(incident)
            incident_id = str(incident.id)

        # 4. Trigger recovery & create immutable operational Intelligence Snapshot
        snapshot = await SelfHealingOrchestrator.orchestrate_recovery(
            db=db,
            incident_id=incident_id,
            detected_cause={
                "detected_root_cause": diagnosis["detected_root_cause"],
                "confidence_score": diagnosis["confidence_score"],
                "impacted_component": diagnosis["impacted_component"],
                "remediation_suggestion": diagnosis["remediation_suggestion"]
            },
            metrics=metrics
        )

        return {
            "status": "success",
            "snapshot_id": str(snapshot.id),
            "incident_id": incident_id,
            "predictions": {
                "failure": fail_pred,
                "degradation": deg_pred,
                "capacity": cap_pred,
                "exhaustion": exh_pred
            },
            "root_cause_diagnosis": diagnosis,
            "operational_snapshot": {
                "id": str(snapshot.id),
                "approval_status": snapshot.approval_status,
                "executed_action": snapshot.executed_action,
                "recovery_validation": snapshot.recovery_validation
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 2. Incidents endpoints
@router.post("/incidents")
async def create_incident(payload: IncidentCreatePayload, db: AsyncSession = Depends(get_db)):
    try:
        incident = AIOpsIncident(
            service_id=payload.service_id,
            severity=payload.severity.upper(),
            status="TRIGGERED",
            summary=payload.summary,
            alerts_log=payload.alerts_log
        )
        db.add(incident)
        await db.commit()
        await db.refresh(incident)
        return {"status": "success", "incident_id": str(incident.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/incidents")
async def list_incidents(db: AsyncSession = Depends(get_db)):
    stmt = select(AIOpsIncident)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "incident_id": str(i.id),
        "service_id": i.service_id,
        "severity": i.severity,
        "status": i.status,
        "summary": i.summary,
        "created_at": i.created_at.isoformat() if i.created_at else None
    } for i in items]


# 3. Policy endpoints
@router.post("/policies")
async def create_policy(payload: PolicyCreatePayload, db: AsyncSession = Depends(get_db)):
    try:
        policy = AIOpsRemediationPolicy(
            name=payload.name,
            action_type=payload.action_type.upper(),
            conditions=payload.conditions,
            auto_execute=payload.auto_execute,
            approvals_required=payload.approvals_required
        )
        db.add(policy)
        await db.commit()
        await db.refresh(policy)
        return {"status": "success", "policy_id": str(policy.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/policies")
async def list_policies(db: AsyncSession = Depends(get_db)):
    stmt = select(AIOpsRemediationPolicy)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "policy_id": str(i.id),
        "name": i.name,
        "action_type": i.action_type,
        "conditions": i.conditions,
        "auto_execute": i.auto_execute
    } for i in items]


# 4. Remediation Operational Snapspots
@router.get("/remediations")
async def list_remediations(db: AsyncSession = Depends(get_db)):
    stmt = select(AIOpsOperationalIntelligenceSnapshot)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "snapshot_id": str(i.id),
        "incident_id": i.incident_id,
        "service_id": i.service_id,
        "infra_region": i.infra_region,
        "predicted_issue": i.predicted_issue,
        "approval_status": i.approval_status,
        "executed_action": i.executed_action,
        "recovery_validation": i.recovery_validation,
        "performance_impact": i.performance_impact,
        "resource_optimization_summary": i.resource_optimization_summary
    } for i in items]


# 5. Resource Optimizations
@router.post("/optimizations")
async def get_resource_optimizations(metrics: Dict[str, Any]):
    return CapacityOptimizationEngine.optimize_resources(metrics)


# 6. Maintenance period scheduler
@router.post("/maintenance")
async def schedule_maintenance(payload: MaintenanceCreatePayload, db: AsyncSession = Depends(get_db)):
    try:
        period = await MaintenanceScheduler.schedule_maintenance(
            db=db,
            description=payload.description,
            target_service=payload.target_service,
            base_time=payload.scheduled_time
        )
        return {"status": "success", "maintenance_id": str(period.id), "scheduled_time": period.scheduled_time.isoformat()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/maintenance")
async def list_maintenance(db: AsyncSession = Depends(get_db)):
    stmt = select(AIOpsMaintenancePeriod)
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [{
        "maintenance_id": str(i.id),
        "description": i.description,
        "target_service": i.target_service,
        "scheduled_time": i.scheduled_time.isoformat() if i.scheduled_time else None,
        "health_checks": i.health_checks
    } for i in items]


# 7. Operational learning feedback loop
@router.post("/feedback")
async def submit_feedback(payload: FeedbackPayload, db: AsyncSession = Depends(get_db)):
    try:
        s_uuid = uuid.UUID(payload.snapshot_id)
        stmt = select(AIOpsOperationalIntelligenceSnapshot).where(AIOpsOperationalIntelligenceSnapshot.id == s_uuid)
        res = await db.execute(stmt)
        snapshot = res.scalar_one_or_none()
        if not snapshot:
            raise HTTPException(status_code=404, detail="Operational snapshot not found")

        learned = OperationalLearningEngine.learn_from_feedback(snapshot, payload.feedback)
        db.add(snapshot)
        await db.commit()
        return {"status": "success", "learned_metrics": learned, "snapshot_id": str(snapshot.id), "knowledge_references": snapshot.knowledge_references}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

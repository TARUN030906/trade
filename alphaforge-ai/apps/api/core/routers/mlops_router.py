import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import json
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.mlops import ModelLifecycleSnapshot
from core.services.mlops_engine import (
    ExperimentTracker,
    HyperparameterOptimizer,
    ValidationEngine,
    DriftDetectionEngine,
    DeploymentManager,
    ModelServingManager
)

router = APIRouter(prefix="/mlops", tags=["MLOps Lifecycle Platform"])

# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------
class ExperimentRunSchema(BaseModel):
    experiment_id: str = Field(..., example="nifty_classifier_run")
    parameters: Dict[str, Any] = Field(default_factory=dict)
    metrics: Dict[str, float] = Field(default_factory=dict)
    dataset_version: str = Field("ds_v1.0", example="ds_v1.0")
    logs: List[str] = Field(default_factory=list)

class HPOptimizeSchema(BaseModel):
    model_name: str = Field(..., example="xgboost_regime_model")
    n_trials: int = Field(5, example=10)
    params_bounds: Optional[Dict[str, List[float]]] = None # e.g. {"learning_rate": [0.01, 0.20]}

class LaunchDeploymentSchema(BaseModel):
    model_id: str = Field(..., example="xgb_model")
    model_version: str = Field(..., example="v1.2.0")
    environment: str = Field("DEV", example="STAGING") # DEV, STAGING, PRODUCTION
    routing_policy: Dict[str, Any] = Field(default_factory=dict) # e.g., {"type": "canary", "canary_weight": 0.20}

class ServingPredictSchema(BaseModel):
    model_id: str
    model_version: str
    feature_vector: List[float] = Field(..., min_items=1)
    model_weights: Optional[List[float]] = None

class DriftTestSchema(BaseModel):
    baseline_data: List[float] = Field(..., min_items=10)
    current_data: List[float] = Field(..., min_items=10)

class GovernanceApproveSchema(BaseModel):
    snapshot_id: uuid.UUID
    approval_status: str = Field("APPROVED", example="APPROVED") # APPROVED, REJECTED
    notes: Optional[str] = Field(None, example="Passes safety bounds and backtest returns target criteria.")

# ---------------------------------------------------------------------------
# HTTP Controllers
# ---------------------------------------------------------------------------
@router.post("/experiments", status_code=status.HTTP_201_CREATED)
async def log_experiment_run(
    payload: ExperimentRunSchema,
    user: Any = Depends(get_current_user)
):
    """Logs trial metrics and hyperparameters tracking metadata."""
    run_details = ExperimentTracker.log_trial_run(
        experiment_id=payload.experiment_id,
        parameters=payload.parameters,
        metrics=payload.metrics,
        logs=payload.logs,
        dataset_version=payload.dataset_version
    )
    return run_details


@router.post("/hyperparameter/optimize", status_code=status.HTTP_200_OK)
def trigger_hyperparameter_opt(
    payload: HPOptimizeSchema,
    user: Any = Depends(get_current_user)
):
    """Runs a hyperparameter optimization study trial simulation using Optuna."""
    bounds = {}
    if payload.params_bounds:
        for k, v in payload.params_bounds.items():
            if len(v) >= 2:
                bounds[k] = (v[0], v[1])

    study_results = HyperparameterOptimizer.run_study(
        model_name=payload.model_name,
        n_trials=payload.n_trials,
        params_bounds=bounds if bounds else None
    )
    return study_results


@router.post("/models/snapshot", status_code=status.HTTP_201_CREATED)
async def create_lifecycle_snapshot(
    model_id: str,
    model_version: str,
    experiment_id: str,
    feature_set_version: str,
    dataset_version: str,
    hyperparameters: Dict[str, Any],
    validation_metrics: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    redis_client: Any = Depends(get_redis_client),
    user: Any = Depends(get_current_user)
):
    """
    Creates an immutable, traceable ModelLifecycleSnapshot record in DB.
    Publishes a 'model_registered' event onto Redis PubSub.
    """
    snapshot = ModelLifecycleSnapshot(
        id=uuid.uuid4(),
        model_id=model_id,
        model_version=model_version,
        experiment_id=experiment_id,
        feature_set_version=feature_set_version,
        dataset_version=dataset_version,
        hyperparameters=hyperparameters,
        validation_metrics=validation_metrics,
        approval_status="PENDING_REVIEW",
        deployment_environment="DEV",
        lifecycle_state="EXPERIMENT",
        audit_metadata={"creator": user.username if hasattr(user, "username") else "system"}
    )
    db.add(snapshot)
    await db.commit()
    await db.refresh(snapshot)

    # Publish message to Redis PubSub
    if redis_client:
        evt = {
            "event_type": "model_registered",
            "snapshot_id": str(snapshot.id),
            "model_id": model_id,
            "model_version": model_version,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis_client.publish("mlops:events", json.dumps(evt))

    return snapshot


@router.get("/snapshots", status_code=status.HTTP_200_OK)
async def query_lifecycle_snapshots(
    model_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session),
    user: Any = Depends(get_current_user)
):
    """Lists versioned model lifecycle snapshots from the audit registry."""
    stmt = select(ModelLifecycleSnapshot)
    if model_id:
        stmt = stmt.where(ModelLifecycleSnapshot.model_id == model_id)
        
    stmt = stmt.order_by(ModelLifecycleSnapshot.created_at.desc())
    res = await db.execute(stmt)
    return res.scalars().all()


@router.post("/deployments", status_code=status.HTTP_200_OK)
async def deploy_model_target(
    payload: LaunchDeploymentSchema,
    db: AsyncSession = Depends(get_db_session),
    redis_client: Any = Depends(get_redis_client),
    user: Any = Depends(get_current_user)
):
    """
    Sets the active deployment environment (STAGING/PRODUCTION) for the snapshot.
    Enforces that active production deployments are APPROVED.
    """
    stmt = select(ModelLifecycleSnapshot).where(
        ModelLifecycleSnapshot.model_id == payload.model_id,
        ModelLifecycleSnapshot.model_version == payload.model_version
    )
    res = await db.execute(stmt)
    snapshot = res.scalars().first()
    
    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model snapshot {payload.model_id}:{payload.model_version} not found in registry."
        )

    # Enforce validation checking for Production deployments
    if payload.environment == "PRODUCTION" and snapshot.approval_status != "APPROVED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deploy a model to PRODUCTION environment unless it is APPROVED by the governing body."
        )

    snapshot.deployment_environment = payload.environment
    snapshot.deployment_timestamp = datetime.now(timezone.utc)
    snapshot.lifecycle_state = "DEPLOYED"
    
    # Store routing policy configuration under audit metadata
    meta = dict(snapshot.audit_metadata)
    meta["routing_policy"] = payload.routing_policy
    snapshot.audit_metadata = meta

    await db.commit()
    await db.refresh(snapshot)

    # Publish message to Redis PubSub
    if redis_client:
        evt = {
            "event_type": "deployment_complete",
            "snapshot_id": str(snapshot.id),
            "model_id": payload.model_id,
            "model_version": payload.model_version,
            "environment": payload.environment,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis_client.publish("mlops:events", json.dumps(evt))

    return snapshot


@router.post("/serving/predict", status_code=status.HTTP_200_OK)
def run_model_inference_serving(
    payload: ServingPredictSchema,
    user: Any = Depends(get_current_user)
):
    """Runs simulated inference using ONNX acceleration parameters matching shapes."""
    weights = payload.model_weights or [0.1] * len(payload.feature_vector)
    
    prob = ModelServingManager.run_onnx_inference(
        model_weights=weights,
        X_inputs=np.array(payload.feature_vector)
    )
    
    return {
        "model_id": payload.model_id,
        "model_version": payload.model_version,
        "prediction_value": 1.0 if prob >= 0.50 else 0.0,
        "probability": prob,
        "engine": "ONNX Runtime Accelerator Simulator"
    }


@router.post("/drift", status_code=status.HTTP_200_OK)
async def detect_features_drift(
    payload: DriftTestSchema,
    model_id: str,
    db: AsyncSession = Depends(get_db_session),
    redis_client: Any = Depends(get_redis_client),
    user: Any = Depends(get_current_user)
):
    """
    Computes Kolmogorov-Smirnov test between a baseline distribution and active live drift telemetry windows.
    If KS drift test returns positive (p-value < 0.05), publishes a drift alert to Redis PubSub.
    """
    drift_output = DriftDetectionEngine.calculate_ks_drift(
        baseline=np.array(payload.baseline_data),
        current=np.array(payload.current_data)
    )

    # Update drift metrics in snapshots table for active models
    if drift_output["drifting"]:
        stmt = (
            update(ModelLifecycleSnapshot)
            .where(ModelLifecycleSnapshot.model_id == model_id)
            .values(
                drift_metrics=drift_output,
                monitoring_status="DRIFTING"
            )
        )
        await db.execute(stmt)
        await db.commit()

        # Publish drift alert to Redis PubSub
        if redis_client:
            evt = {
                "event_type": "drift_detected",
                "model_id": model_id,
                "ks_statistic": drift_output["ks_statistic"],
                "p_value": drift_output["p_value"],
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            await redis_client.publish("mlops:events", json.dumps(evt))

    return drift_output


@router.post("/governance/approve", status_code=status.HTTP_250_CREATED if False else status.HTTP_200_OK)
async def transition_approval_state(
    payload: GovernanceApproveSchema,
    db: AsyncSession = Depends(get_db_session),
    redis_client: Any = Depends(get_redis_client),
    user: Any = Depends(get_current_user)
):
    """
    Performs governance approval workflows.
    Updates the approval_status of the `ModelLifecycleSnapshot` to APPROVED or REJECTED.
    """
    stmt = select(ModelLifecycleSnapshot).where(ModelLifecycleSnapshot.id == payload.snapshot_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lifecycle Snapshot with ID {payload.snapshot_id} not found."
        )

    snapshot.approval_status = payload.approval_status
    if payload.approval_status == "APPROVED":
        snapshot.lifecycle_state = "VALIDATED"
    else:
        snapshot.lifecycle_state = "RETIRED"

    meta = dict(snapshot.audit_metadata)
    meta["review_notes"] = payload.notes
    meta["reviewed_by"] = user.username if hasattr(user, "username") else "governance_agent"
    meta["reviewed_at"] = datetime.now(timezone.utc).isoformat()
    snapshot.audit_metadata = meta

    await db.commit()
    await db.refresh(snapshot)

    # Publish state changes to Redis PubSub
    if redis_client:
        evt = {
            "event_type": "approval_updated",
            "snapshot_id": str(snapshot.id),
            "model_id": snapshot.model_id,
            "approval_status": payload.approval_status,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis_client.publish("mlops:events", json.dumps(evt))

    return snapshot

import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel, Field

from database import get_db_session
from core.routers.oms import get_current_user_or_mock
from core.models.deployment_snapshot import DeploymentSnapshot
from core.services.devops.deployment import DeploymentManager
from core.services.devops.environment import EnvironmentManager
from core.services.devops.configuration import ConfigurationManager
from core.services.devops.secrets import SecretsManager
from core.services.devops.backup import BackupManager, RestoreManager
from core.services.devops.security import CertificateManager
from core.services.devops.health import HealthCheckManager

router = APIRouter(prefix="/devops", tags=["DevOps & Infrastructure Automation"])

# Pydantic Schemas for DevOps operations
class TriggerDeploymentRequest(BaseModel):
    environment: str = Field(..., example="production")
    version: str = Field(..., example="v2.0.0")
    git_commit: str = Field(..., example="8f3c4db8")
    docker_tag: str = Field(..., example="alphaforge-api:v2.0.0")
    strategy: str = Field(..., example="ROLLING") # ROLLING, BLUE_GREEN, CANARY
    triggered_by: Optional[str] = "ADMIN-UI"

class ScaleReplicaRequest(BaseModel):
    environment: str = Field(..., example="staging")
    replica_count: int = Field(..., gt=0, le=10, example=3)

class StoreSecretPayload(BaseModel):
    key: str = Field(..., example="NEW_SERVICE_API_SECRET")
    value: str = Field(..., example="my-ultra-secret_token")

class RestoreBackupRequest(BaseModel):
    backup_id: str = Field(..., example="backup_20260723_120000")


@router.post("/deployments")
async def trigger_deployment(
    payload: TriggerDeploymentRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Triggers automated deployment sequence (Build -> Test -> Security Scan -> Deploy).
    """
    dm = DeploymentManager()
    try:
        snap = await dm.execute_deployment(
            db=db,
            environment=payload.environment,
            version=payload.version,
            git_commit=payload.git_commit,
            docker_tag=payload.docker_tag,
            strategy=payload.strategy,
            triggered_by=payload.triggered_by or current_user.username
        )
        return {
            "status": "SUCCESS",
            "deployment": snap.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deployment execution halted: {e}")


@router.get("/deployments", response_model=List[Dict[str, Any]])
async def list_deployments(
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Fetches the history of all deployment snapshots.
    """
    query = (
        select(DeploymentSnapshot)
        .order_by(desc(DeploymentSnapshot.created_at))
        .limit(limit)
    )
    res = await db.execute(query)
    snaps = res.scalars().all()
    return [snap.to_dict() for snap in snaps]


@router.post("/deployments/rollback/{deployment_id}")
async def rollback_deployment(
    deployment_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Instantly rolls back configuration to the previous stable state linked by snapshot.
    """
    dm = DeploymentManager()
    success = await dm.trigger_rollback(db, deployment_id, triggered_by=current_user.username)
    if not success:
        raise HTTPException(status_code=404, detail="Deployment snapshot not found or already static.")
    return {"status": "SUCCESS", "message": f"Rollback for deployment {deployment_id} executed successfully"}


@router.get("/environments")
async def get_environments_nodes(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Returns lists of Kubernetes ready hosts, status flags and load balancer IPs.
    """
    em = EnvironmentManager()
    return em.get_environments()


@router.post("/environments/scale")
async def scale_environment_nodes(
    payload: ScaleReplicaRequest,
    current_user = Depends(get_current_user_or_mock)
):
    """
    Scales pod replica node mappings for local/testing/staging/production cluster instances.
    """
    em = EnvironmentManager()
    success = em.scale_replicas(payload.environment, payload.replica_count)
    if not success:
        raise HTTPException(status_code=404, detail=f"Target environment {payload.environment} not active.")
    return {
        "status": "SUCCESS",
        "environment": em.get_env_details(payload.environment)
    }


@router.get("/backups")
async def list_backups(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Fetches historical SQLite/S3 backups register.
    """
    bm = BackupManager()
    return bm.list_backups()


@router.post("/backups")
async def trigger_backup(
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Creates a new database snapshot backup and packages configuration logs.
    """
    bm = BackupManager()
    try:
        meta = await bm.create_backup(db, triggered_by=current_user.username)
        return {
            "status": "SUCCESS",
            "backup": meta
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/backups/restore")
async def restore_system_backup(
    payload: RestoreBackupRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Restores the database state using backup ID parameters.
    """
    rm = RestoreManager()
    try:
        success = await rm.restore_backup(payload.backup_id, db)
        return {"status": "SUCCESS", "message": f"Backup {payload.backup_id} restored."}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Requested backup snapshot file not found.")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Database restoration script crashed: {e}")


@router.get("/health")
async def get_system_health_metrics(
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Detailed system resource load percentages and microservice health logs.
    """
    hc = HealthCheckManager()
    return await hc.get_system_health(db)


@router.get("/certificates")
async def get_ssl_certificates(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Lists wildcard domain HTTPS certificate metadata parameters.
    """
    cm = CertificateManager()
    return cm.get_certificates()


@router.post("/certificates/renew")
async def renew_ssl_certificate(
    domain: str = Query(..., examples=["api.alphaforge.ai"]),
    current_user = Depends(get_current_user_or_mock)
):
    """
    Initiates cert verification renew handshake for Let's Encrypt certificates.
    """
    cm = CertificateManager()
    renewed = cm.renew_certificate(domain)
    return {"status": "SUCCESS", "certificate": renewed}


@router.get("/releases")
async def get_releases_list(
    current_user = Depends(get_current_user_or_mock)
):
    """
    Returns release logs, tagged binary images, and changelogs description profiles.
    """
    return [
        {
            "tag": "v1.0.0",
            "name": "Alpha-Forge Foundation Launch",
            "created_at": "2026-07-01T00:00:00Z",
            "changelog": "Initial release with live trading, multi-brokers connections, and risk checker engines.",
            "stable": True
        },
        {
            "tag": "v1.1.0",
            "name": "Research Platform Update",
            "created_at": "2026-07-15T00:00:00Z",
            "changelog": "Added financial-indicators parsers, news-analyzers sentiment mapping, and PDF report memo engine.",
            "stable": True
        },
        {
            "tag": "v2.0.0-rc1",
            "name": "Automation Platform Release Candidate",
            "created_at": "2026-07-23T00:00:00Z",
            "changelog": "Incorporating rolling deployments pipelines, system backups, clusters replicas checks, and SSL cert controllers.",
            "stable": False
        }
    ]

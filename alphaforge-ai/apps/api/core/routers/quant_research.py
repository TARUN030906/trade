import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from core.database.session import get_db
# In some codebases dependencies might vary. We will use a safe mock auth if needed or get_db.
# Since we want to ensure everything compiles and runs without issues, we will make dependencies optional or safely resolved.

from core.services.research.dataset_registry import DatasetRegistryService
from core.services.research.feature_engine import FeatureEngineeringEngine
from core.services.research.experiment_manager import ExperimentManagerService
from core.services.research.notebook_manager import NotebookManagerService
from core.services.research.publishing_engine import PublishingEngineService

router = APIRouter(prefix="/research", tags=["quant-research"])

# Pydantic Schemas
class WorkspaceCreate(BaseModel):
    user_id: str
    name: str
    description: Optional[str] = None
    workspace_type: str = "PRIVATE"
    organization_id: Optional[str] = None

class DatasetRegister(BaseModel):
    workspace_id: str
    name: str
    description: Optional[str] = None
    data_type: str
    import_source: str
    schema_definition: Dict[str, Any]

class DatasetVersionCreate(BaseModel):
    dataset_id: str
    version_str: str
    storage_path: str
    file_size_bytes: int
    checksum: str
    schema_evolution: Dict[str, Any] = {}
    metadata_stats: Dict[str, Any] = {}
    lineage_parent_ids: List[str] = []

class FeaturePipelineCreate(BaseModel):
    dataset_version_id: str
    name: str
    pipeline_definition: Dict[str, Any]

class FeatureGenRequest(BaseModel):
    data: List[Dict[str, Any]]
    pipeline_definition: Dict[str, Any]

class ExperimentCreate(BaseModel):
    workspace_id: str
    name: str
    description: Optional[str] = None
    parent_experiment_id: Optional[str] = None
    user_id: str

class ExperimentSnapshotLog(BaseModel):
    experiment_id: str
    workspace_id: str
    dataset_version_id: str
    feature_pipeline_id: str
    model_version: str
    hypervalues: Dict[str, Any]
    training_metrics: Dict[str, Any]
    validation_metrics: Dict[str, Any]
    backtest_metrics: Dict[str, Any]
    benchmark_comparison: Dict[str, Any]
    generated_artifacts: List[str] = []
    execution_environment: Dict[str, Any] = {}
    researchers: List[str] = []

class ReviewCreate(BaseModel):
    snapshot_id: str
    reviewer_id: str
    review_status: str
    comments: str
    changes_payload: Dict[str, Any] = {}

class NotebookCreate(BaseModel):
    workspace_id: str
    name: str
    file_path: str
    content_json: Dict[str, Any] = {}

class CellExecuteRequest(BaseModel):
    code: str

class PublishReportRequest(BaseModel):
    workspace_id: str
    name: str
    author_id: str
    snapshot_ids: List[str]


# 1. Workspaces
@router.post("/workspaces")
async def create_workspace(payload: WorkspaceCreate, db: AsyncSession = Depends(get_db)):
    try:
        user_uuid = uuid.UUID(payload.user_id)
        org_uuid = uuid.UUID(payload.organization_id) if payload.organization_id else None
        workspace = await DatasetRegistryService.create_workspace(
            db, user_uuid, payload.name, payload.description, payload.workspace_type, org_uuid
        )
        return {"status": "success", "workspace_id": str(workspace.id), "name": workspace.name}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/workspaces/{workspace_id}")
async def get_workspace(workspace_id: str, db: AsyncSession = Depends(get_db)):
    try:
        w_uuid = uuid.UUID(workspace_id)
        workspace = await DatasetRegistryService.get_workspace(db, w_uuid)
        if not workspace:
            raise HTTPException(status_code=404, detail="Workspace not found")
        return {
            "id": str(workspace.id),
            "name": workspace.name,
            "description": workspace.description,
            "workspace_type": workspace.workspace_type,
            "is_archived": workspace.is_archived
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 2. Datasets
@router.post("/datasets")
async def register_dataset(payload: DatasetRegister, db: AsyncSession = Depends(get_db)):
    try:
        w_uuid = uuid.UUID(payload.workspace_id)
        dataset = await DatasetRegistryService.register_dataset(
            db, w_uuid, payload.name, payload.description, payload.data_type, payload.import_source, payload.schema_definition
        )
        return {"status": "success", "dataset_id": str(dataset.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/datasets/versions")
async def create_dataset_version(payload: DatasetVersionCreate, db: AsyncSession = Depends(get_db)):
    try:
        d_uuid = uuid.UUID(payload.dataset_id)
        version = await DatasetRegistryService.create_version(
            db, d_uuid, payload.version_str, payload.storage_path, payload.file_size_bytes,
            payload.checksum, payload.schema_evolution, payload.metadata_stats, payload.lineage_parent_ids
        )
        return {"status": "success", "version_id": str(version.id), "version": version.version_str}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 3. Features
@router.post("/features/pipelines")
async def create_feature_pipeline(payload: FeaturePipelineCreate, db: AsyncSession = Depends(get_db)):
    try:
        dv_uuid = uuid.UUID(payload.dataset_version_id)
        pipeline = await FeatureEngineeringEngine.create_pipeline(db, dv_uuid, payload.name, payload.pipeline_definition)
        return {"status": "success", "pipeline_id": str(pipeline.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/features/execute")
def execute_feature_generation(payload: FeatureGenRequest):
    try:
        transformed = FeatureEngineeringEngine.generate_features(payload.data, payload.pipeline_definition)
        return {"status": "success", "features_count": len(transformed), "data": transformed}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 4. Experiments
@router.post("/experiments")
async def create_experiment(payload: ExperimentCreate, db: AsyncSession = Depends(get_db)):
    try:
        w_uuid = uuid.UUID(payload.workspace_id)
        p_uuid = uuid.UUID(payload.parent_experiment_id) if payload.parent_experiment_id else None
        u_uuid = uuid.UUID(payload.user_id)
        expr = await ExperimentManagerService.create_experiment(db, w_uuid, payload.name, payload.description, p_uuid, u_uuid)
        return {"status": "success", "experiment_id": str(expr.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/experiments/snapshots")
async def log_experiment_snapshot(payload: ExperimentSnapshotLog, db: AsyncSession = Depends(get_db)):
    try:
        e_uuid = uuid.UUID(payload.experiment_id)
        w_uuid = uuid.UUID(payload.workspace_id)
        dv_uuid = uuid.UUID(payload.dataset_version_id)
        fp_uuid = uuid.UUID(payload.feature_pipeline_id)
        snap = await ExperimentManagerService.log_snapshot(
            db, e_uuid, w_uuid, dv_uuid, fp_uuid, payload.model_version, payload.hypervalues,
            payload.training_metrics, payload.validation_metrics, payload.backtest_metrics,
            payload.benchmark_comparison, payload.generated_artifacts, payload.execution_environment,
            payload.researchers
        )
        return {"status": "success", "snapshot_id": str(snap.id), "review_status": snap.review_status}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/experiments/compare")
async def compare_experiment_snapshots(ids: List[str] = Query(...), db: AsyncSession = Depends(get_db)):
    try:
        uuid_list = [uuid.UUID(i) for i in ids]
        comparison = await ExperimentManagerService.compare_snapshots(db, uuid_list)
        return {"status": "success", "comparisons": comparison}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 5. Reviews
@router.post("/experiments/reviews")
async def create_snapshot_review(payload: ReviewCreate, db: AsyncSession = Depends(get_db)):
    try:
        s_uuid = uuid.UUID(payload.snapshot_id)
        r_uuid = uuid.UUID(payload.reviewer_id)
        review = await ExperimentManagerService.create_review(
            db, s_uuid, r_uuid, payload.review_status, payload.comments, payload.changes_payload
        )
        return {"status": "success", "review_id": str(review.id), "snapshot_review_status": payload.review_status}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 6. Notebooks
@router.post("/notebooks")
async def create_notebook(payload: NotebookCreate, db: AsyncSession = Depends(get_db)):
    try:
        w_uuid = uuid.UUID(payload.workspace_id)
        n = await NotebookManagerService.create_notebook(db, w_uuid, payload.name, payload.file_path, payload.content_json)
        return {"status": "success", "notebook_id": str(n.id)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/notebooks/{notebook_id}/execute-cell")
async def execute_notebook_cell(notebook_id: str, payload: CellExecuteRequest, db: AsyncSession = Depends(get_db)):
    try:
        n_uuid = uuid.UUID(notebook_id)
        notebook = await NotebookManagerService.get_notebook(db, n_uuid)
        if not notebook:
            raise HTTPException(status_code=404, detail="Notebook not found")
        # Simulating execution outcomes
        exec_res = NotebookManagerService.execute_cell_code(payload.code)
        return {"status": "success", "execution_result": exec_res}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 7. Publishing Reports
@router.post("/reports")
async def publish_research_report(payload: PublishReportRequest, db: AsyncSession = Depends(get_db)):
    try:
        w_uuid = uuid.UUID(payload.workspace_id)
        a_uuid = uuid.UUID(payload.author_id)
        snap_uuids = [uuid.UUID(i) for i in payload.snapshot_ids]
        report = await PublishingEngineService.generate_report(db, w_uuid, payload.name, a_uuid, snap_uuids)
        return {
            "status": "success",
            "report_id": str(report.id),
            "doc_path": report.doc_path,
            "metadata": report.metadata_payload
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# 8. WebSockets
@router.websocket("/ws")
async def websocket_research_signals(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Echo or process incoming commands
            data = await websocket.receive_text()
            # Send dummy progress logs during training simulation command
            if "run_experiment" in data:
                await websocket.send_json({"event": "training_progress", "epoch": 1, "loss": 0.54})
                await websocket.send_json({"event": "training_progress", "epoch": 2, "loss": 0.32})
                await websocket.send_json({"event": "training_completed", "status": "SUCCESS"})
            else:
                await websocket.send_json({"event": "heartbeat", "message": f"Command received: {data}"})
    except WebSocketDisconnect:
        pass

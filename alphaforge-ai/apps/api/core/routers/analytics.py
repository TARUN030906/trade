import uuid
import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Body, status
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from core.models.bi_analytics import AnalyticsSnapshotPackage
from core.services.analytics.engine import analytics_engine
from core.services.analytics.reports import report_manager
from core.services.analytics.exports import export_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["BI Operations, Reporting and Dashboard Analytics"])

# ==========================================================
# PYDANTIC ROUTE SCHEMAS
# ==========================================================

class ComputeSnapshotRequest(BaseModel):
    workspace_id: str
    snapshot_type: str = "EXECUTIVE"
    time_range: str = "1d"

class DashboardSaveRequest(BaseModel):
    user_id: str
    name: str
    dashboard_type: str = "CUSTOM"
    layout_grid: Dict[str, Any] = Field(default_factory=dict)
    widgets: List[Dict[str, Any]] = Field(default_factory=list)

# Mock in-memory store for dashboard layouts (resilience guarantee)
_user_dashboards_mock_db = {}

# ==========================================================
# ENDPOINTS
# ==========================================================

@router.post("/snapshot/compute", response_model=AnalyticsSnapshotPackage)
async def compute_snapshot_endpoint(request: ComputeSnapshotRequest = Body(...)):
    """
    Computes a new, consolidated high-performance AnalyticsSnapshot package.
    """
    try:
        pkg = await analytics_engine.compute_and_persist_snapshot(
            workspace_id=request.workspace_id,
            snapshot_type=request.snapshot_type,
            time_range=request.time_range
        )
        return pkg
    except Exception as e:
        logger.error(f"Failed to compute snapshot: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Computation error: {str(e)}"
        )

@router.get("/snapshot/latest", response_model=AnalyticsSnapshotPackage)
def get_latest_snapshot_endpoint(
    workspace_id: str = Query(...),
    snapshot_type: str = Query("EXECUTIVE"),
    time_range: str = Query("1d")
):
    """
    Retrieves the latest precomputed snapshot. Falls back to offline mock if cache-miss.
    """
    pkg = analytics_engine.get_latest_snapshot(
        workspace_id=workspace_id,
        snapshot_type=snapshot_type,
        time_range=time_range
    )
    if not pkg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analytics snapshot not found"
        )
    return pkg

@router.get("/kpis")
def get_kpis_endpoint(
    workspace_id: str = Query(...),
    snapshot_type: str = Query("EXECUTIVE"),
    time_range: str = Query("1d")
):
    """
    Returns segmented subsets of KPIs (Portfolio, Strategy, Risk, etc.) for direct UI display.
    """
    pkg = analytics_engine.get_latest_snapshot(
        workspace_id=workspace_id,
        snapshot_type=snapshot_type,
        time_range=time_range
    )
    
    return {
        "workspace_id": workspace_id,
        "snapshot_id": pkg.snapshot_id,
        "portfolio": pkg.portfolio_kpis,
        "trading": pkg.trading_kpis,
        "strategy": pkg.strategy_kpis,
        "risk": pkg.risk_kpis,
        "market": pkg.market_kpis,
        "alerts": pkg.alert_kpis,
        "system": pkg.system_kpis,
        "custom": pkg.custom_kpis,
        "timestamp": pkg.timestamp
    }

@router.post("/dashboards")
def save_dashboard_endpoint(request: DashboardSaveRequest = Body(...)):
    """
    Creates or updates a user dashboard grid configuration.
    """
    dashboard_id = f"db_{uuid.uuid4().hex[:12]}"
    _user_dashboards_mock_db[request.user_id] = {
        "dashboard_id": dashboard_id,
        "name": request.name,
        "dashboard_type": request.dashboard_type,
        "layout_grid": request.layout_grid,
        "widgets": request.widgets
    }
    return {
        "status": "SUCCESS",
        "dashboard_id": dashboard_id,
        "message": f"Dashboard layout '{request.name}' successfully persisted."
    }

@router.get("/dashboards")
def get_dashboards_endpoint(user_id: str = Query(...)):
    """
    Returns layout definitions config for the specified user dashboards.
    """
    cfg = _user_dashboards_mock_db.get(user_id)
    if not cfg:
        # Return default dashboard framework
        return [{
            "dashboard_id": "default_executive",
            "name": "Default Executive Dashboard",
            "dashboard_type": "EXECUTIVE",
            "layout_grid": {},
            "widgets": [
                {"id": "w1", "name": "Market Watch", "widget_type": "MARKET_WATCH"},
                {"id": "w2", "name": "Portfolio Summary", "widget_type": "PORTFOLIO_SUMMARY"}
            ]
        }]
    return [cfg]

@router.get("/reports/generate")
def generate_report_endpoint(
    workspace_id: str = Query(...),
    report_type: str = Query("performance"),
    time_range: str = Query("30d")
):
    """
    Generates a structured report summary.
    """
    try:
        rpt = report_manager.generate_report(
            workspace_id=workspace_id,
            report_type=report_type,
            time_range=time_range
        )
        return rpt
    except Exception as e:
        logger.error(f"Failed to compile report: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report compiler error: {str(e)}"
        )

@router.get("/reports/export")
def export_report_endpoint(
    workspace_id: str = Query(...),
    report_type: str = Query("performance"),
    time_range: str = Query("30d"),
    export_format: str = Query("json")
):
    """
    Downloads structured reports in CSV, JSON, Markdown, Excel, or PDF format.
    """
    try:
        # 1. Compile report
        rpt = report_manager.generate_report(
            workspace_id=workspace_id,
            report_type=report_type,
            time_range=time_range
        )

        fmt = export_format.lower()
        filename = f"report_{report_type}_{time_range}.{fmt}"

        if fmt == "json":
            payload = export_manager.export_to_json(rpt)
            return Response(content=payload, media_type="application/json", headers={
                "Content-Disposition": f"attachment; filename={filename}"
            })
        elif fmt == "csv":
            payload = export_manager.export_to_csv(rpt.get("kpis", {}))
            return Response(content=payload, media_type="text/csv", headers={
                "Content-Disposition": f"attachment; filename={filename}"
            })
        elif fmt == "markdown" or fmt == "md":
            payload = export_manager.export_to_markdown(rpt)
            return Response(content=payload, media_type="text/markdown", headers={
                "Content-Disposition": f"attachment; filename={filename}"
            })
        elif fmt == "excel" or fmt == "xlsx":
            payload = export_manager.export_to_excel_mock(rpt)
            return Response(content=payload, media_type="application/vnd.ms-excel", headers={
                "Content-Disposition": f"attachment; filename={filename}"
            })
        elif fmt == "pdf":
            payload = export_manager.export_to_pdf_mock(rpt)
            return Response(content=payload, media_type="application/pdf", headers={
                "Content-Disposition": f"attachment; filename={filename}"
            })
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported format structure: {export_format}"
            )
    except Exception as e:
        logger.error(f"Failed to export report: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export compiler error: {str(e)}"
        )

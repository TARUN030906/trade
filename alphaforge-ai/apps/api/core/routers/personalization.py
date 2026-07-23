import logging
import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db_session
from core.models.personalization import WorkspaceConfigSnapshot
from core.services.personalization.sync import workspace_sync_manager, ConfigVersionManager
from core.services.personalization.manager import WatchlistManager
from core.services.personalization.layouts import LayoutManager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/personalization", tags=["Personalization & Layouts"])

@router.post("/sync")
async def sync_workspace(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session)
):
    """
    Synchronizes client-side workspace snapshot containing theme, preferences,
    layout positioning grids, drawings, watchlists and custom keyboard shortcuts.
    Performs conflict resolution via Last-Write-Wins (LWW) version comparison.
    """
    try:
        updated_snapshot = await workspace_sync_manager.merge_sync_packages(db, payload)
        return updated_snapshot
    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as e:
        logger.error(f"Sync workspace error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error syncing settings.")

@router.get("/snapshots")
async def get_snapshot(
    workspace_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Fetches the latest active snapshot object for the workspace configuration.
    """
    stmt = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()
    if not snapshot:
        # Return a default mock snapshot template
        default_layout = LayoutManager.get_default_layouts()
        return {
            "snapshot_id": str(uuid.uuid4()),
            "workspace_id": workspace_id,
            "user_id": str(uuid.uuid4()),
            "config_version": 1,
            "theme": "dark",
            "preferences": {},
            "dashboard_layouts": default_layout["dashboard"],
            "chart_layouts": default_layout["charts"],
            "watchlists": {},
            "shortcuts": {},
            "widget_configs": {},
            "startup_configs": {},
            "last_sync_at": None,
            "device_metadata": {},
            "timestamp": None
        }
    return snapshot.to_dict()

@router.post("/rollback")
async def rollback_snapshot(
    workspace_id: str = Query(...),
    version: int = Query(...),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Reverts workspace configuration back to a specific target version.
    """
    restored = await ConfigVersionManager.rollback_to_version(db, workspace_id, version)
    if not restored:
        raise HTTPException(status_code=404, detail=f"Configuration history version {version} not found for workspace {workspace_id}")
    return restored.to_dict()

@router.get("/watchlists/export")
async def export_watchlist(
    workspace_id: str,
    format_type: str = Query("json", pattern="^(json|csv)$"),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Export active watchlist symbols to JSON or CSV formats.
    """
    stmt = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()
    
    watchlists = {}
    if snapshot and snapshot.watchlists:
        watchlists = snapshot.watchlists
        
    outcome = WatchlistManager.parse_watchlist_export(watchlists, format_type)
    return {"format": format_type, "content": outcome}

@router.post("/watchlists/import")
def import_watchlist(
    format_type: str = Query("json", pattern="^(json|csv)$"),
    content: str = Query(...),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Accepts text symbols inputs to import new watchlist array structure.
    """
    try:
        parsed = WatchlistManager.parse_watchlist_import(content, format_type)
        return parsed
    except Exception as e:
        logger.error(f"Import watchlist error: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to parse imported watchlist content: {str(e)}")


from core.dependencies.auth import get_current_active_user
from datetime import datetime

@router.post("/devices/register")
async def register_device(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    try:
        user_id = current_user.id
        device_id = payload.get("device_id")
        device_name = payload.get("device_name", "Unknown Device")
        device_type = payload.get("device_type", "desktop")
        push_sub = payload.get("push_subscription")
        if not device_id:
            raise HTTPException(status_code=400, detail="device_id is required")
        res = await workspace_sync_manager.register_device(
            db, user_id, device_id, device_name, device_type, push_sub
        )
        return res
    except Exception as e:
        logger.error(f"Error registering device: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/devices")
async def get_devices(
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    try:
        user_id = current_user.id
        return await workspace_sync_manager.get_user_devices(db, user_id)
    except Exception as e:
        logger.error(f"Error listing devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/devices/revoke/{device_id}")
async def revoke_device(
    device_id: str,
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    try:
        user_id = current_user.id
        success = await workspace_sync_manager.revoke_device(db, user_id, device_id)
        if not success:
            raise HTTPException(status_code=404, detail="Device not found")
        return {"status": "revoked"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error revoking device: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync/snapshot")
async def sync_snapshot(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    try:
        user_id = current_user.id
        device_id = payload.get("device_id")
        workspace_id = payload.get("workspace_id")
        client_version = payload.get("client_version", 1)
        op_log_version = payload.get("op_log_version", 0)
        pending_ops_count = payload.get("pending_ops_count", 0)
        network_state = payload.get("network_state", {})
        cache_version = payload.get("cache_version", "1.0.0")
        local_operations = payload.get("local_operations", [])

        if not device_id or not workspace_id:
            raise HTTPException(status_code=400, detail="device_id and workspace_id are required")

        result = await workspace_sync_manager.sync_device_snapshot(
            db,
            user_id,
            device_id,
            workspace_id,
            client_version,
            op_log_version,
            pending_ops_count,
            network_state,
            cache_version,
            local_operations
        )
        return result
    except Exception as e:
        logger.error(f"Error in device snapshot sync: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/push/subscribe")
async def push_subscribe(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    try:
        user_id = current_user.id
        device_id = payload.get("device_id")
        subscription = payload.get("subscription")
        if not device_id or not subscription:
            raise HTTPException(status_code=400, detail="device_id and subscription details are required")
        # Save subscription
        from core.models.personalization import UserDevice
        stmt = select(UserDevice).where(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        res = await db.execute(stmt)
        device = res.scalars().first()
        if device:
            device.push_subscription = subscription
            db.add(device)
            await db.commit()
            return {"status": "subscribed"}
        else:
            raise HTTPException(status_code=404, detail="Device not registered")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error subscribing to push: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/push/simulate")
async def push_simulate(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    current_user: Any = Depends(get_current_active_user)
):
    """
    Simulates sending alerts (workflow, risk, news, macro, corporate)
    by publishing them to the sync event bus channels.
    """
    try:
        user_id = current_user.id
        alert_type = payload.get("alert_type", "workflow")
        alert_message = payload.get("message", "Test alert message")
        
        # Publish notification event to Redis
        from core.services.personalization.sync import _publish_sync_event
        await _publish_sync_event("push.notification_sent", {
            "user_id": str(user_id),
            "alert_type": alert_type,
            "message": alert_message,
            "timestamp": datetime.utcnow().isoformat()
        })
        return {"status": "simulated", "alert_type": alert_type, "message": alert_message}
    except Exception as e:
        logger.error(f"Error simulating push: {e}")
        raise HTTPException(status_code=500, detail=str(e))


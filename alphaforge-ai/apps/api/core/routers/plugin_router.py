import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.plugin import PluginExecutionSnapshot
from core.services.plugin_engine import (
    PluginManifestValidator,
    PermissionManager,
    CapabilityManager,
    PluginSandboxRuntime,
    DeveloperSDKEngine
)

router = APIRouter(prefix="/plugin", tags=["Plugin SDK & Developer Registry"])

# Mock marketplace list database
DEFAULT_MARKETPLACE_PLUGINS = {
    "plg_rsi_alert": {
        "plugin_id": "plg_rsi_alert",
        "name": "Custom RSI Alert Indicator",
        "description": "Fires custom indicator alerts on standard divergences.",
        "author": "AlphaTraders.io",
        "rating": 4.85,
        "category": "Chart Indicator",
        "price": "Free",
        "version": "1.2.0",
        "granted_capabilities": ["CHART_API", "ALERT_API"],
        "active_permissions": {"api_rate_limit": 60, "actions": ["query_metric"]}
    },
    "plg_binance_feed": {
        "plugin_id": "plg_binance_feed",
        "name": "Binance Spot Connector",
        "description": "Stream WebSocket prices directly from Binance exchange API.",
        "author": "DeFi Systems LLC",
        "rating": 4.92,
        "category": "Market Data Connector",
        "price": "$49/mo",
        "version": "2.0.4",
        "granted_capabilities": ["MARKET_DATA_API"],
        "active_permissions": {"api_rate_limit": 500, "actions": ["write_feed"]}
    }
}

@router.post("/install", status_code=status.HTTP_201_CREATED)
async def install_plugin(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Decodes an uploaded plugin manifest, validates the digital signature/capabilities structure,
    registers it into the Snapshot repository, and fires event status updates over Redis.
    """
    manifest = payload.get("manifest")
    if not manifest:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing manifest specifications in uploaded bundle payload."
        )

    val_res = PluginManifestValidator.validate_manifest(manifest)
    if not val_res["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Manifest validation rejection: {val_res['reason']}"
        )

    plugin_id = manifest["plugin_id"]
    version = manifest["version"]
    publisher_id = manifest["publisher_id"]

    # Register snap log
    snapshot = PluginExecutionSnapshot(
        plugin_id=plugin_id,
        version=version,
        publisher_id=publisher_id,
        manifest_version=manifest.get("manifest_version", "1.0.0"),
        granted_capabilities=val_res["capabilities"],
        active_permissions=val_res["permissions"],
        runtime_state="ACTIVE",
        resource_usage={"cpu_pct": 0.0, "memory_mb": 0.0},
        api_call_metrics={"calls": 0, "errors": 0},
        error_log_summary=["Plugin installed and initialized safely."]
    )

    db.add(snapshot)
    await db.commit()
    await db.refresh(snapshot)

    # Publish lifecycle event
    event_payload = {
        "plugin_id": plugin_id,
        "version": version,
        "action": "INSTALLED",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    await redis.publish("plugin_installed", json.dumps(event_payload))

    # Grant Capabilities alerts
    for cap in val_res["capabilities"]:
        cap_payload = {
            "plugin_id": plugin_id,
            "capability_granted": cap,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis.publish("capability_granted", json.dumps(cap_payload))

    return {
        "status": "installed",
        "plugin_id": plugin_id,
        "granted_capabilities": val_res["capabilities"],
        "validation": val_res["reason"]
    }


@router.post("/toggle/{plugin_id}", status_code=status.HTTP_200_OK)
async def toggle_plugin_activity(
    plugin_id: str,
    active: bool,
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Enables/disables third-party plugins lifecycle tracks.
    """
    stmt = select(PluginExecutionSnapshot).where(PluginExecutionSnapshot.plugin_id == plugin_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plugin ID {plugin_id} not registered."
        )

    snapshot.runtime_state = "ACTIVE" if active else "INACTIVE"
    snapshot.last_execution_timestamp = datetime.now(timezone.utc)
    await db.commit()

    action_label = "ENABLED" if active else "DISABLED"
    await redis.publish("plugin_updated", json.dumps({
        "plugin_id": plugin_id,
        "action": action_label,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }))

    return {
        "plugin_id": plugin_id,
        "active": active,
        "state": snapshot.runtime_state
    }


@router.get("/marketplace", response_model=List[Dict[str, Any]])
async def query_marketplace_listings():
    """
    Returns lists of discovery components ratings, categories, publishers, versions.
    """
    return list(DEFAULT_MARKETPLACE_PLUGINS.values())


@router.post("/execute/{plugin_id}", status_code=status.HTTP_200_OK)
async def execute_sandboxed_plugin_signal(
    plugin_id: str,
    required_capability: Optional[str] = None,
    required_action: Optional[str] = None,
    simulated_mem: float = 24.5,
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Simulates calling plugin code functions in the platform, validating boundary permissions
    and compiling CPU/RAM execution metrics snapshots.
    """
    stmt = select(PluginExecutionSnapshot).where(PluginExecutionSnapshot.plugin_id == plugin_id)
    res = await db.execute(stmt)
    snapshot = res.scalars().first()

    if not snapshot:
        # Load from defaults
        mock_def = DEFAULT_MARKETPLACE_PLUGINS.get(plugin_id)
        if not mock_def:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plugin {plugin_id} not found."
            )
        snapshot = PluginExecutionSnapshot(
            plugin_id=plugin_id,
            version=mock_def["version"],
            publisher_id=mock_def["author"],
            granted_capabilities=mock_def["granted_capabilities"],
            active_permissions=mock_def["active_permissions"],
            runtime_state="ACTIVE",
            resource_usage={"cpu_pct": 0.0, "memory_mb": 0.0},
            api_call_metrics={"calls": 0, "errors": 0},
            error_log_summary=[]
        )

    # 1. Inspect capability grants
    if required_capability:
        cap_ok = CapabilityManager.check_capability(snapshot.granted_capabilities, required_capability)
        if not cap_ok:
            snapshot.runtime_state = "ERROR"
            snapshot.error_log_summary.append("SecurityValidationError: Missing capability grant.")
            snapshot.api_call_metrics = {"calls": snapshot.api_call_metrics.get("calls", 0) + 1, "errors": snapshot.api_call_metrics.get("errors", 0) + 1}
            if db:
                await db.commit()
            
            # Pub Event Error
            await redis.publish("plugin_error", json.dumps({
                "plugin_id": plugin_id,
                "error": f"SecurityException: Missing required {required_capability} capability assignment."
            }))

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"SecurityException: Missing required {required_capability} capability assignment."
            )

    # 2. Inspect rate boundaries check
    calls_count = snapshot.api_call_metrics.get("calls", 0)
    rate_ok = PermissionManager.check_rate_limits(snapshot.active_permissions, calls_count)
    if not rate_ok:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="RateLimitExceeded: Plugin exceeded rate call allowances."
        )

    # 3. Running code block mock function under limits
    limits = {
        "memory_limit_mb": snapshot.active_permissions.get("memory_limit_mb", 64.0),
        "cpu_time_limit_ms": 300.0,
        "simulated_mem": simulated_mem
    }

    def compute_sum(a, b):
        return a + b

    sandbox_res = await PluginSandboxRuntime.execute_sandboxed(compute_sum, [10, 15], limits)

    # 4. Save state metrics audit
    snapshot.last_execution_timestamp = datetime.now(timezone.utc)
    snapshot.api_call_metrics = {
        "calls": calls_count + 1,
        "errors": snapshot.api_call_metrics.get("errors", 0) if sandbox_res["success"] else snapshot.api_call_metrics.get("errors", 0) + 1
    }
    snapshot.resource_usage = sandbox_res["metrics"]
    
    if not sandbox_res["success"]:
        snapshot.runtime_state = "ERROR"
        snapshot.error_log_summary.append(sandbox_res["error"])
        await redis.publish("plugin_error", json.dumps({
            "plugin_id": plugin_id,
            "error": sandbox_res["error"]
        }))
    
    if db:
        await db.commit()

    return {
        "plugin_id": plugin_id,
        "execute_status": "COMPLETED" if sandbox_res["success"] else "FAILED",
        "sandbox_result": sandbox_res["result"],
        "sandbox_error": sandbox_res["error"],
        "metrics": sandbox_res["metrics"]
    }


@router.get("/sdk/boilerplate", response_model=Dict[str, Any])
async def get_sdk_boilerplate(plugin_id: str, language: str = "ts"):
    """
    Downloads custom workspace plugin package boilerplates.
    """
    return DeveloperSDKEngine.generate_boilerplate(plugin_id, language)

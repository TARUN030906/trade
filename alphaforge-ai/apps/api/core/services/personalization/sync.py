import logging
import uuid
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import redis.asyncio as aioredis
from sqlalchemy import select

from core.models.personalization import WorkspaceConfigSnapshot, WorkspaceConfigHistory
from core.services.personalization.manager import PreferenceManager, ShortcutManager
from core.services.personalization.layouts import LayoutManager

logger = logging.getLogger(__name__)

# Fallback in-memory Redis replication cache for local or system testing
_sync_redis_mock_cache = {}

async def _publish_sync_event(channel: str, payload: Dict[str, Any]):
    """
    Publishes workspace event logs to Redis event streams if active.
    """
    try:
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        pool = get_redis_pool()
        if pool:
            redis_conn = Redis(connection_pool=pool)
            await redis_conn.publish(channel, json.dumps(payload))
            await redis_conn.aclose()
    except Exception as e:
        logger.debug(f"Offline mode: Redis event publish bypassed: {e}")

class ConfigVersionManager:
    """
    Tracks workspace layout configuration updates, generates snapshots,
    inserts rollback logs and tracks configuration versions.
    """
    
    @classmethod
    async def create_history_log(cls, db_session, snapshot: WorkspaceConfigSnapshot, diff: Dict[str, Any], device_meta: Dict[str, Any]) -> WorkspaceConfigHistory:
        """
        Appends delta and increments configuration version.
        """
        history = WorkspaceConfigHistory(
            snapshot_id=snapshot.id,
            workspace_id=snapshot.workspace_id,
            config_version=snapshot.config_version,
            diff_data=diff,
            device_metadata=device_meta
        )
        db_session.add(history)
        return history

    @classmethod
    async def rollback_to_version(cls, db_session, workspace_id: str, version: int) -> Optional[WorkspaceConfigSnapshot]:
        """
        Reverts active configuration of workspace snapshot to specific version log.
        """
        # 1. Fetch snapshot
        stmt = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
        res = await db_session.execute(stmt)
        snapshot = res.scalars().first()
        if not snapshot:
            return None

        # 2. Fetch history corresponding to version
        hist_stmt = select(WorkspaceConfigHistory).where(
            WorkspaceConfigHistory.workspace_id == workspace_id,
            WorkspaceConfigHistory.config_version == version
        )
        res_h = await db_session.execute(hist_stmt)
        history = res_h.scalars().first()
        if not history:
            return None

        # Reapply coordinates from history log (reconstructing snapshot fields)
        restored_data = history.diff_data.get("full_state", {})
        if restored_data:
            snapshot.theme = restored_data.get("theme", snapshot.theme)
            snapshot.preferences = restored_data.get("preferences", snapshot.preferences)
            snapshot.dashboard_layouts = restored_data.get("dashboard_layouts", snapshot.dashboard_layouts)
            snapshot.chart_layouts = restored_data.get("chart_layouts", snapshot.chart_layouts)
            snapshot.watchlists = restored_data.get("watchlists", snapshot.watchlists)
            snapshot.shortcuts = restored_data.get("shortcuts", snapshot.shortcuts)
            snapshot.widget_configs = restored_data.get("widget_configs", snapshot.widget_configs)
            snapshot.startup_configs = restored_data.get("startup_configs", snapshot.startup_configs)
            
            # Increment configuration version to track rollback event
            snapshot.config_version += 1
            snapshot.last_sync_at = datetime.utcnow()
            
            db_session.add(snapshot)
            await db_session.commit()
            return snapshot
        return None

class WorkspaceSyncManager:
    """
    Orchestrates synchronization states between multiple user devices.
    Resolves discrepancies using Last-Write-Wins (LWW) resolution strategies.
    Uses Redis caching layer to guarantee low latency.
    """

    def __init__(self, redis_client: Optional[Any] = None):
        self.redis = redis_client

    async def get_cached_snapshot(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetches snapshot from cache to avoid database overhead.
        """
        cache_key = f"workspace:sync:{workspace_id}"
        try:
            if self.redis:
                data = await self.redis.get(cache_key)
                if data:
                    return json.loads(data)
            else:
                return _sync_redis_mock_cache.get(cache_key)
        except Exception as e:
            logger.error(f"Redis cache fetch failure: {e}")
        return None

    async def set_cached_snapshot(self, workspace_id: str, snapshot_data: Dict[str, Any]):
        """
        Stores snapshot in cache with 1 day expiry.
        """
        cache_key = f"workspace:sync:{workspace_id}"
        try:
            if self.redis:
                await self.redis.setex(cache_key, 86400, json.dumps(snapshot_data))
            else:
                _sync_redis_mock_cache[cache_key] = snapshot_data
        except Exception as e:
            logger.error(f"Redis cache set failure: {e}")

    async def merge_sync_packages(self, db_session, client_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolves device synchronization mismatch.
        Compares config_version and timestamp coordinates to merge profiles.
        """
        workspace_id = client_snapshot.get("workspace_id")
        user_id_str = client_snapshot.get("user_id")
        if not workspace_id or not user_id_str:
            raise ValueError("Invalid snapshot data: workspace_id and user_id are required.")

        user_id = uuid.UUID(user_id_str)

        # 1. Check Redis cache
        cached = await self.get_cached_snapshot(workspace_id)
        if cached:
            db_version = cached.get("config_version", 0)
        else:
            # Fallback to query Database
            stmt = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
            res = await db_session.execute(stmt)
            snapshot_db = res.scalars().first()
            if snapshot_db:
                cached = snapshot_db.to_dict()
                db_version = snapshot_db.config_version
                await self.set_cached_snapshot(workspace_id, cached)
            else:
                db_version = 0

        client_version = client_snapshot.get("config_version", 1)

        # Conflict resolution logic using Last-Write-Wins (LWW) and version comparison
        if db_version >= client_version and cached:
            # Server snapshot is newer or identical. Return server snapshot to update client
            return cached

        # Client snapshot is newer. Persist to DB.
        stmt = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
        res = await db_session.execute(stmt)
        snapshot_db = res.scalars().first()

        if not snapshot_db:
            snapshot_db = WorkspaceConfigSnapshot(
                workspace_id=workspace_id,
                user_id=user_id,
                config_version=client_version,
                theme=client_snapshot.get("theme", "dark"),
                preferences=client_snapshot.get("preferences", {}),
                dashboard_layouts=client_snapshot.get("dashboard_layouts", {}),
                chart_layouts=client_snapshot.get("chart_layouts", {}),
                watchlists=client_snapshot.get("watchlists", {}),
                shortcuts=client_snapshot.get("shortcuts", {}),
                widget_configs=client_snapshot.get("widget_configs", {}),
                startup_configs=client_snapshot.get("startup_configs", {}),
                device_metadata=client_snapshot.get("device_metadata", {}),
                last_sync_at=datetime.utcnow()
            )
            db_session.add(snapshot_db)
        else:
            # Capture diff for history logs before overwriting
            diff_state = {
                "full_state": {
                    "theme": snapshot_db.theme,
                    "preferences": snapshot_db.preferences,
                    "dashboard_layouts": snapshot_db.dashboard_layouts,
                    "chart_layouts": snapshot_db.chart_layouts,
                    "watchlists": snapshot_db.watchlists,
                    "shortcuts": snapshot_db.shortcuts,
                    "widget_configs": snapshot_db.widget_configs,
                    "startup_configs": snapshot_db.startup_configs
                }
            }
            await ConfigVersionManager.create_history_log(
                db_session, 
                snapshot_db, 
                diff_state, 
                snapshot_db.device_metadata
            )

            # Reapply fields from client
            snapshot_db.config_version = client_version
            snapshot_db.theme = client_snapshot.get("theme", snapshot_db.theme)
            snapshot_db.preferences = client_snapshot.get("preferences", snapshot_db.preferences)
            snapshot_db.dashboard_layouts = client_snapshot.get("dashboard_layouts", snapshot_db.dashboard_layouts)
            snapshot_db.chart_layouts = client_snapshot.get("chart_layouts", snapshot_db.chart_layouts)
            snapshot_db.watchlists = client_snapshot.get("watchlists", snapshot_db.watchlists)
            snapshot_db.shortcuts = client_snapshot.get("shortcuts", snapshot_db.shortcuts)
            snapshot_db.widget_configs = client_snapshot.get("widget_configs", snapshot_db.widget_configs)
            snapshot_db.startup_configs = client_snapshot.get("startup_configs", snapshot_db.startup_configs)
            snapshot_db.device_metadata = client_snapshot.get("device_metadata", snapshot_db.device_metadata)
            snapshot_db.last_sync_at = datetime.utcnow()
            
            db_session.add(snapshot_db)

        await db_session.commit()

        # Update cache
        updated_dict = snapshot_db.to_dict()
        await self.set_cached_snapshot(workspace_id, updated_dict)

        # Trigger event bus updates
        await _publish_sync_event("workspace.sync_completed", {
            "workspace_id": workspace_id,
            "user_id": str(user_id),
            "version": client_version,
            "timestamp": datetime.utcnow().isoformat()
        })

        return updated_dict

    async def register_device(self, db_session, user_id: uuid.UUID, device_id: str, device_name: str, device_type: str, push_sub: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Registers or updates a client device for tracking and push notifications.
        """
        from core.models.personalization import UserDevice
        stmt = select(UserDevice).where(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        res = await db_session.execute(stmt)
        device = res.scalars().first()

        if not device:
            device = UserDevice(
                user_id=user_id,
                device_id=device_id,
                device_name=device_name,
                device_type=device_type,
                is_trusted=True,
                push_subscription=push_sub,
                last_seen_at=datetime.utcnow()
            )
            db_session.add(device)
            logger.info(f"Registered new device: {device_id} for user: {user_id}")
        else:
            device.device_name = device_name
            device.device_type = device_type
            device.last_seen_at = datetime.utcnow()
            if push_sub is not None:
                device.push_subscription = push_sub
            db_session.add(device)
            logger.info(f"Updated existing device: {device_id} for user: {user_id}")

        await db_session.commit()
        await db_session.refresh(device)

        await _publish_sync_event("device.registered", {
            "user_id": str(user_id),
            "device_id": device_id,
            "device_name": device_name,
            "timestamp": datetime.utcnow().isoformat()
        })
        return device.to_dict()

    async def get_user_devices(self, db_session, user_id: uuid.UUID) -> List[Dict[str, Any]]:
        """
        Fetches all registered and active devices for a user.
        """
        from core.models.personalization import UserDevice
        stmt = select(UserDevice).where(UserDevice.user_id == user_id, UserDevice.is_trusted == True)
        res = await db_session.execute(stmt)
        devices = res.scalars().all()
        return [d.to_dict() for d in devices]

    async def revoke_device(self, db_session, user_id: uuid.UUID, device_id: str) -> bool:
        """
        Revokes trust credentials for a active registered device.
        """
        from core.models.personalization import UserDevice
        stmt = select(UserDevice).where(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        res = await db_session.execute(stmt)
        device = res.scalars().first()

        if not device:
            return False

        device.is_trusted = False
        db_session.add(device)
        await db_session.commit()

        await _publish_sync_event("device.revoked", {
            "user_id": str(user_id),
            "device_id": device_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        return True

    async def sync_device_snapshot(
        self,
        db_session,
        user_id: uuid.UUID,
        device_id: str,
        workspace_id: str,
        client_version: int,
        op_log_version: int,
        pending_ops_count: int,
        network_state: Dict[str, Any],
        cache_version: str,
        local_operations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Process incremental operation logs from a client, reconciles workspace snapshot,
        resolves conflicts via LWW per-field / item comparisons, persists events,
        and saves updated device synchronization details.
        """
        from core.models.personalization import (
            WorkspaceConfigSnapshot,
            DeviceSynchronizationSnapshot,
            OfflineOperationLog
        )

        # 1. Fetch or create workspace config snapshot
        stmt_snap = select(WorkspaceConfigSnapshot).where(WorkspaceConfigSnapshot.workspace_id == workspace_id)
        res_snap = await db_session.execute(stmt_snap)
        snapshot = res_snap.scalars().first()

        is_new_snapshot = False
        if not snapshot:
            is_new_snapshot = True
            default_layout = LayoutManager.get_default_layouts()
            snapshot = WorkspaceConfigSnapshot(
                workspace_id=workspace_id,
                user_id=user_id,
                config_version=1,
                theme="dark",
                preferences={},
                dashboard_layouts=default_layout.get("dashboard", {}),
                chart_layouts=default_layout.get("charts", {}),
                watchlists={},
                shortcuts={},
                widget_configs={},
                startup_configs={},
                device_metadata={"client_id": device_id},
                last_sync_at=datetime.utcnow()
            )
            db_session.add(snapshot)
            await db_session.flush()

        server_base_version = snapshot.config_version

        # 2. Process Client Local Operations
        # Sort operations by op_log_version or client_timestamp
        sorted_operations = sorted(
            local_operations,
            key=lambda op: (op.get("op_log_version", 0), op.get("client_timestamp", ""))
        )

        processed_count = 0
        conflict_ops = []
        applied_ops_info = []

        for op in sorted_operations:
            op_type = op.get("operation_type")
            entity_type = op.get("entity_type")
            entity_id = op.get("entity_id")
            payload = op.get("payload", {})
            client_ts_str = op.get("client_timestamp")
            op_ver = op.get("op_log_version", 0)

            try:
                client_ts = datetime.fromisoformat(client_ts_str.replace("Z", "+00:00"))
            except Exception:
                client_ts = datetime.utcnow()

            # Record operation log in DB
            op_log = OfflineOperationLog(
                user_id=user_id,
                device_id=device_id,
                workspace_id=workspace_id,
                operation_type=op_type,
                entity_type=entity_type,
                entity_id=entity_id,
                payload=payload,
                client_timestamp=client_ts,
                op_log_version=op_ver,
                is_synced=True
            )
            db_session.add(op_log)

            # Check if this operation conflicts (i.e. server version was updated but client was operating on old state)
            # Standard resolution is Last-Write-Wins (LWW) based on operation timestamp compared to server last update.
            is_conflict = False
            if not is_new_snapshot and snapshot.updated_at and client_ts < snapshot.updated_at:
                is_conflict = True

            # If conflict, we document it, but apply LWW logic (deterministic field merging)
            if is_conflict:
                conflict_ops.append({
                    "entity_type": entity_type,
                    "entity_id": entity_id,
                    "op_log_version": op_ver,
                    "message": "Outdated client operation. Resolved via Last-Write-Wins logic."
                })

            # Apply mutation to central workspace configuration
            if entity_type == "preferences":
                # Merge dictionary keys
                snapshot.preferences = PreferenceManager.merge_preferences(snapshot.preferences, payload)
            elif entity_type == "theme":
                snapshot.theme = payload.get("theme", snapshot.theme)
            elif entity_type == "watchlist":
                # Watchlist updates
                wl_data = dict(snapshot.watchlists or {})
                if op_type == "DELETE":
                    wl_data.pop(entity_id, None)
                else:
                    # CREATE or UPDATE
                    wl_data[entity_id] = payload
                snapshot.watchlists = wl_data
            elif entity_type == "layout":
                # Layout structure update
                layouts = dict(snapshot.dashboard_layouts or {})
                layouts[entity_id] = payload
                snapshot.dashboard_layouts = layouts
            elif entity_type == "chart_configurations" or entity_type == "chart_layouts":
                charts = dict(snapshot.chart_layouts or {})
                charts[entity_id] = payload
                snapshot.chart_layouts = charts
            elif entity_type == "research_notes":
                prefs = dict(snapshot.preferences or {})
                notes = prefs.get("research_notes", {})
                if op_type == "DELETE":
                    notes.pop(entity_id, None)
                else:
                    notes[entity_id] = payload
                prefs["research_notes"] = notes
                snapshot.preferences = prefs
            elif entity_type == "shortcuts":
                snapshot.shortcuts = ShortcutManager.merge_shortcuts(snapshot.shortcuts, payload)
            
            processed_count += 1
            applied_ops_info.append({
                "op_log_version": op_ver,
                "entity_type": entity_type,
                "operation_type": op_type
            })

        # Save config snapshot update if new operations were applied
        if processed_count > 0:
            snapshot.config_version += 1
            snapshot.last_sync_at = datetime.utcnow()
            snapshot.device_metadata = {
                "client_id": device_id,
                "sync_client_version": client_version,
                "sync_op_version": op_log_version
            }
            db_session.add(snapshot)
            await db_session.flush()

            # Record Workspace Config History Log
            diff_state = {
                "full_state": snapshot.to_dict(),
                "applied_operations": applied_ops_info
            }
            await ConfigVersionManager.create_history_log(
                db_session,
                snapshot,
                diff_state,
                snapshot.device_metadata
            )

        # 3. Create or Fetch Device Synchronization Snapshot Tracker
        stmt_sync = select(DeviceSynchronizationSnapshot).where(
            DeviceSynchronizationSnapshot.device_id == device_id,
            DeviceSynchronizationSnapshot.workspace_id == workspace_id
        )
        res_sync = await db_session.execute(stmt_sync)
        sync_snapshot = res_sync.scalars().first()

        latest_op_version = op_log_version
        sync_status = "COMPLETED"
        conflict_summary = None

        if len(conflict_ops) > 0:
            sync_status = "CONFLICT"
            conflict_summary = {
                "total_conflicts": len(conflict_ops),
                "conflicts": conflict_ops,
                "resolution": "Applied Last-Write-Wins (LWW) based on chronological timestamp."
            }

        # Cache data freshness state
        freshness_state = "FRESH"
        if snapshot.config_version > client_version + 1:
            freshness_state = "STALE"

        resolved_ops_json = [{"op_log_version": op.get("op_log_version"), "entity": op.get("entity_type"), "type": op.get("operation_type")} for op in sorted_operations]

        if not sync_snapshot:
            sync_snapshot = DeviceSynchronizationSnapshot(
                device_id=device_id,
                user_id=user_id,
                workspace_id=workspace_id,
                client_version=client_version + (1 if processed_count > 0 else 0),
                op_log_version=latest_op_version,
                pending_operations=resolved_ops_json,
                sync_status=sync_status,
                conflict_summary=conflict_summary,
                last_successful_sync=datetime.utcnow(),
                network_state=network_state,
                cache_version=cache_version,
                data_freshness=freshness_state
            )
            db_session.add(sync_snapshot)
        else:
            sync_snapshot.client_version = client_version + (1 if processed_count > 0 else 0)
            sync_snapshot.op_log_version = latest_op_version
            sync_snapshot.pending_operations = [{"op_log_version": op.get("op_log_version"), "entity": op.get("entity_type"), "type": op.get("operation_type")} for op in sorted_operations]
            sync_snapshot.sync_status = sync_status
            sync_snapshot.conflict_summary = conflict_summary
            sync_snapshot.last_successful_sync = datetime.utcnow()
            sync_snapshot.network_state = network_state
            sync_snapshot.cache_version = cache_version
            sync_snapshot.data_freshness = freshness_state
            db_session.add(sync_snapshot)

        await db_session.commit()
        await db_session.refresh(sync_snapshot)
        await db_session.refresh(snapshot)

        # Set Redis Cache with updated central workspace config
        updated_config_dict = snapshot.to_dict()
        await self.set_cached_snapshot(workspace_id, updated_config_dict)

        # Trigger event bus updates
        event_channel = "workspace.sync_completed" if sync_status == "COMPLETED" else "workspace.conflict_detected"
        await _publish_sync_event(event_channel, {
            "workspace_id": workspace_id,
            "user_id": str(user_id),
            "device_id": device_id,
            "version": snapshot.config_version,
            "sync_status": sync_status,
            "conflict_details": conflict_summary,
            "timestamp": datetime.utcnow().isoformat()
        })

        return {
            "sync_snapshot": sync_snapshot.to_dict(),
            "workspace_config": updated_config_dict
        }

# Singleton sync coordinator
workspace_sync_manager = WorkspaceSyncManager()


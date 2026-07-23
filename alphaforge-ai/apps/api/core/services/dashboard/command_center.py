import json
import logging
import time
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.bi_analytics import DashboardSnapshot, UserDashboard, DashboardWidget
from redis_client import get_redis_client

logger = logging.getLogger(__name__)

class AnalyticsCache:
    """
    Manages caching layer over Redis with local memory fallback to optimize database read paths.
    """
    def __init__(self) -> None:
        self.redis = get_redis_client()
        self._local_cache = {}

    def get_cached_snapshot(self, user_id: str) -> Optional[Dict[str, Any]]:
        cache_key = f"dashboard:snapshot:{user_id}"
        # Check Local Cache
        if cache_key in self._local_cache:
            entry = self._local_cache[cache_key]
            if time.time() - entry["ts"] < 30.0: # 30s cache TTL
                return entry["data"]
        
        # Check Redis
        try:
            val = self.redis.get(cache_key)
            if val:
                data = json.loads(val)
                self._local_cache[cache_key] = {"data": data, "ts": time.time()}
                return data
        except Exception as e:
            logger.warning(f"Failed to query Redis cache: {e}")
        return None

    def cache_snapshot(self, user_id: str, data: Dict[str, Any]) -> None:
        cache_key = f"dashboard:snapshot:{user_id}"
        self._local_cache[cache_key] = {"data": data, "ts": time.time()}
        try:
            self.redis.set(cache_key, json.dumps(data), ex=60) # 1 minute TTL
        except Exception as e:
            logger.warning(f"Failed to write to Redis cache: {e}")


class WidgetManager:
    """
    Manages the lifecycle and configurations of visual widgets attached to user dashboards.
    """
    async def get_widgets(self, db: AsyncSession, dashboard_id: uuid.UUID) -> List[Dict[str, Any]]:
        stmt = select(DashboardWidget).where(DashboardWidget.dashboard_id == dashboard_id)
        res = await db.execute(stmt)
        widgets = res.scalars().all()
        return [
            {
                "id": str(w.id),
                "name": w.name,
                "widget_type": w.widget_type,
                "config": w.config or {}
            }
            for w in widgets
        ]

    async def add_widget(
        self,
        db: AsyncSession,
        dashboard_id: uuid.UUID,
        name: str,
        widget_type: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        widget = DashboardWidget(
            dashboard_id=dashboard_id,
            name=name,
            widget_type=widget_type,
            config=config
        )
        db.add(widget)
        await db.flush()
        return {
            "id": str(widget.id),
            "name": widget.name,
            "widget_type": widget.widget_type,
            "config": widget.config
        }


class DashboardConfigurationService:
    """
    Manages loading and persisting customized dashboard configurations and drag-and-drop grids layouts.
    """
    async def get_user_dashboard(self, db: AsyncSession, user_id: uuid.UUID) -> Optional[Dict[str, Any]]:
        stmt = select(UserDashboard).where(UserDashboard.user_id == user_id).order_by(UserDashboard.is_default.desc())
        res = await db.execute(stmt)
        dashboard = res.scalars().first()
        if not dashboard:
            return None

        # Load widgets
        wm = WidgetManager()
        widgets = await wm.get_widgets(db, dashboard.id)

        return {
            "dashboard_id": str(dashboard.id),
            "name": dashboard.name,
            "dashboard_type": dashboard.dashboard_type,
            "layout_grid": dashboard.layout_grid or {},
            "is_default": dashboard.is_default,
            "widgets": widgets
        }

    async def save_user_layout(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        name: str,
        layout_grid: Dict[str, Any],
        widgets_data: List[Dict[str, Any]],
        dashboard_type: str = "CUSTOM"
    ) -> Dict[str, Any]:
        # Check if default dashboard exists
        stmt = select(UserDashboard).where(UserDashboard.user_id == user_id, UserDashboard.name == name)
        res = await db.execute(stmt)
        dashboard = res.scalars().first()

        if not dashboard:
            dashboard = UserDashboard(
                user_id=user_id,
                name=name,
                layout_grid=layout_grid,
                dashboard_type=dashboard_type,
                is_default=True
            )
            db.add(dashboard)
            await db.flush()
        else:
            dashboard.layout_grid = layout_grid
            # Delete old widgets and re-insert
            del_stmt = select(DashboardWidget).where(DashboardWidget.dashboard_id == dashboard.id)
            del_res = await db.execute(del_stmt)
            for old_w in del_res.scalars().all():
                await db.delete(old_w)
            await db.flush()

        wm = WidgetManager()
        created_widgets = []
        for wd in widgets_data:
            cw = await wm.add_widget(
                db,
                dashboard.id,
                wd.get("name", "Widget"),
                wd.get("widget_type", "KPI"),
                wd.get("config", {})
            )
            created_widgets.append(cw)

        await db.commit()
        return {
            "dashboard_id": str(dashboard.id),
            "name": dashboard.name,
            "layout_grid": dashboard.layout_grid,
            "widgets": created_widgets
        }


class InsightTimeline:
    """
    History log recording system accomplishments, alerts triggers, and decision evaluations.
    """
    def generate_timeline(
        self,
        insights: List[Dict[str, Any]],
        goals: List[Dict[str, Any]],
        alerts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        timeline = []
        import time

        # Aggregate insights
        for ins in insights:
            timeline.append({
                "id": ins.get("id", f"timeline_{uuid.uuid4().hex[:6]}"),
                "event_type": "INSIGHT",
                "title": f"New {ins.get('type', 'SYSTEM')} Insight",
                "message": ins.get("message", ""),
                "timestamp": ins.get("timestamp", time.time())
            })

        # Aggregate goals achievements
        for goal in goals:
            if goal.get("status") == "ACHIEVED":
                import datetime
                ts_str = goal.get("achieved_at")
                ts = time.time()
                if ts_str:
                    try:
                        ts = datetime.datetime.fromisoformat(ts_str.replace("Z", "+00:00")).timestamp()
                    except Exception:
                        pass
                timeline.append({
                    "id": f"goal_{goal.get('id')}",
                    "event_type": "GOAL_ACHIEVED",
                    "title": "Goal Accomplished!",
                    "message": f"Target goal '{goal.get('name')}' successfully completed at target value of {goal.get('target_value')}.",
                    "timestamp": ts
                })

        # Aggregate alerts
        for alert in alerts:
            timeline.append({
                "id": alert.get("id", f"alert_{uuid.uuid4().hex[:6]}"),
                "event_type": "ALERT",
                "title": f"Alert Triggered",
                "message": alert.get("message", ""),
                "timestamp": alert.get("timestamp", time.time())
            })

        # Sort timeline descending by timestamp
        return sorted(timeline, key=lambda x: x["timestamp"], reverse=True)


class RealTimeMetricsService:
    """
    Real-Time stream metrics dispatcher supporting local WebSocket channels registers.
    """
    def __init__(self) -> None:
        self.active_connections: Dict[str, List[Any]] = {}

    def register_client(self, user_id: str, websocket: Any) -> None:
        uid = str(user_id)
        if uid not in self.active_connections:
            self.active_connections[uid] = []
        self.active_connections[uid].append(websocket)

    def remove_client(self, user_id: str, websocket: Any) -> None:
        uid = str(user_id)
        if uid in self.active_connections:
            if websocket in self.active_connections[uid]:
                self.active_connections[uid].remove(websocket)
            if not self.active_connections[uid]:
                del self.active_connections[uid]

    async def broadcast_to_user(self, user_id: str, data: Dict[str, Any]) -> None:
        uid = str(user_id)
        if uid in self.active_connections:
            dead_connections = []
            for ws in self.active_connections[uid]:
                try:
                    await ws.send_json(data)
                except Exception:
                    dead_connections.append(ws)
            for ws in dead_connections:
                self.remove_client(uid, ws)


class CommandCenterService:
    """
    Core CommandCenter orchestrator linking layouts configuration, caching, timelines,
    and event publishing.
    """
    def __init__(self) -> None:
        self.cache = AnalyticsCache()
        self.widgets = WidgetManager()
        self.config = DashboardConfigurationService()
        self.timeline = InsightTimeline()
        self.streaming = RealTimeMetricsService()

    async def compile_unified_center(
        self,
        db: AsyncSession,
        user_id: uuid.UUID
    ) -> Dict[str, Any]:
        """
        Runs the full KPI aggregation pipeline, computes Decision Intelligence indexes,
        tracks Goal achievements, runs prioritizers, formats news sentiment, and encapsulates
        everything into an immutable single view response cached across services.
        """
        # Check Cache first
        cached = self.cache.get_cached_snapshot(str(user_id))
        if cached:
            return cached

        # Aggregation engine
        from core.services.dashboard.kpi_aggregation import kpi_aggregation_engine
        snapshot = await kpi_aggregation_engine.aggregate_dashboard_snapshot(db, user_id)

        # Retrieve trades for performance ratios
        trades = kpi_aggregation_engine._load_historical_trades()
        
        # Performance ratios
        from core.services.dashboard.personal_analytics import personal_analytics_engine
        perf_ratios = personal_analytics_engine.calculate_ratios(trades)

        # Decision support indices
        from core.services.dashboard.decision_intelligence import decision_intelligence_engine
        intel = decision_intelligence_engine.calculate_metrics(
            portfolio_value=snapshot.portfolio_value,
            daily_pnl=snapshot.daily_pnl,
            win_rate=perf_ratios["win_rate"],
            sharpe_ratio=perf_ratios["sharpe_ratio"],
            max_drawdown=perf_ratios["max_drawdown"],
            margin_usage_pct=0.35, # mock sample
            ai_agreement=snapshot.ai_confidence_score,
            limits_violated=0
        )

        # Goals tracking
        from core.services.dashboard.goals import goal_tracking_service
        goals = goal_tracking_service.evaluate_goals(str(user_id), perf_ratios)

        # Prioritize alerts
        from core.services.dashboard.alerts import alert_prioritization_engine
        alerts_list = [
            {"id": "a_1", "type": "RISK", "message": "Drawdown warning in Strategy 'EMA Cross'.", "priority": "HIGH"},
            {"id": "a_2", "type": "PRICE", "message": "Bitcoin price exceeded target alert $65k.", "priority": "MEDIUM"},
            {"id": "a_3", "type": "AI", "message": "High confidence recommend signal generated on AAPL.", "priority": "LOW"}
        ]
        priority_report = alert_prioritization_engine.prioritize_alerts(alerts_list)

        # Build timeline
        timeline_list = self.timeline.generate_timeline(
            insights=snapshot.generated_insights.get("data", []) if snapshot.generated_insights else [],
            goals=goals,
            alerts=alerts_list
        )

        # Get configured user layout
        layout_cfg = await self.config.get_user_dashboard(db, user_id)
        if not layout_cfg:
            layout_cfg = {
                "dashboard_id": "default_center",
                "name": "Default Command Center",
                "layout_grid": {},
                "widgets": [
                    {"id": "w_today_pnl", "name": "Today's P&L", "widget_type": "TODAY_PNL"},
                    {"id": "w_portfolio_perf", "name": "Strategy Performance", "widget_type": "STRATEGY_PERFORMANCE"},
                    {"id": "w_live_holdings", "name": "Live Holdings", "widget_type": "LIVE_HOLDINGS"},
                    {"id": "w_recs", "name": "AI Recommendations", "widget_type": "AI_RECOMMENDATIONS"},
                    {"id": "w_risk", "name": "Risk Summary", "widget_type": "RISK_SUMMARY"},
                    {"id": "w_goals", "name": "Goal Tracker", "widget_type": "GOAL_TRACKER"},
                    {"id": "w_timeline", "name": "Insight Timeline", "widget_type": "INSIGHT_TIMELINE"},
                    {"id": "w_alerts", "name": "Alert Center", "widget_type": "ALERT_CENTER"}
                ]
            }

        # Build final wrapper dictionary
        result = {
            "snapshot_id": str(snapshot.id),
            "user_id": str(user_id),
            "portfolio_value": snapshot.portfolio_value,
            "daily_pnl": snapshot.daily_pnl,
            "unrealized_pnl": snapshot.unrealized_pnl,
            "risk_score": intel["risk_score"],
            "ai_confidence_score": intel["ai_confidence_score"],
            "active_alerts": snapshot.active_alerts,
            "scores": {
                "portfolio_health_score": intel["portfolio_health_score"],
                "trading_discipline_score": intel["trading_discipline_score"],
                "capital_allocation_score": intel["capital_allocation_score"]
            },
            "summaries": {
                "daily_summary": intel["daily_summary"],
                "weekly_summary": intel["weekly_summary"]
            },
            "recommendations": intel["actionable_recommendations"],
            "goals": goals,
            "alerts": priority_report,
            "timeline": timeline_list,
            "layout": layout_cfg,
            "analytics_ratios": perf_ratios,
            "system_health": snapshot.system_health,
            "timestamp": snapshot.timestamp.timestamp()
        }

        # Write to Cache & Broadcast dynamic update
        self.cache.cache_snapshot(str(user_id), result)
        await self.streaming.broadcast_to_user(str(user_id), {"event": "dashboard_updated", "data": result})

        return result

command_center_service = CommandCenterService()

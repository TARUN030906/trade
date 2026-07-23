import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.models.marketplace import Strategy, CreatorProfile, StrategyPerformanceSnapshot, Subscription, CommunityDiscussion, CommunityComment
from core.services.strategy.performance_verification import PerformanceVerificationEngine
from core.services.strategy.subscription_manager import SubscriptionManager
from core.services.strategy.leaderboard import LeaderboardEngine
from core.services.strategy.community_service import CommunityService
from core.services.strategy.portfolio_replication import PortfolioReplicationEngine

router = APIRouter(prefix="/marketplace", tags=["marketplace"])

# Real-time WebSocket connection registry
active_connections: List[WebSocket] = []

@router.get("/strategies")
async def list_marketplace_strategies(
    strategy_type: Optional[str] = None,
    time_horizon: Optional[str] = None,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Search and discover published, approved strategies.
    Supports filtering by horizontal segment and algorithm type.
    """
    from sqlalchemy import select
    stmt = select(Strategy).where(Strategy.is_published == True).where(Strategy.status == "APPROVED")
    if strategy_type:
        stmt = stmt.where(Strategy.strategy_type == strategy_type)
    if time_horizon:
        stmt = stmt.where(Strategy.time_horizon == time_horizon)
        
    res = await db.execute(stmt)
    strategies = res.scalars().all()
    
    # Enrich with latest snapshot details
    out = []
    for s in strategies:
        snap_stmt = select(StrategyPerformanceSnapshot).where(StrategyPerformanceSnapshot.strategy_id == s.id).order_by(desc_time := StrategyPerformanceSnapshot.timestamp.desc()).limit(1)
        snap_res = await db.execute(snap_stmt)
        snap = snap_res.scalar_one_or_none()
        
        out.append({
            "id": str(s.id),
            "name": s.name,
            "description": s.description,
            "strategy_type": s.strategy_type,
            "time_horizon": s.time_horizon,
            "asset_universe": s.asset_universe,
            "current_version": s.current_version,
            "historical_return": float(snap.historical_return) if snap else 0.0,
            "sharpe_ratio": float(snap.sharpe_ratio) if snap else 0.0,
            "max_drawdown": float(snap.max_drawdown) if snap else 0.0,
            "risk_score": float(snap.risk_score) if snap else 0.0,
            "num_subscribers": int(snap.num_subscribers) if snap else 0
        })
    return out

@router.get("/leaderboard")
async def get_leaderboard(
    limit: int = 10,
    offset: int = 0,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Query current strategy league tables (utilizes LeaderboardEngine).
    """
    return await LeaderboardEngine.get_top_strategies(db, limit, offset)

@router.post("/strategies/{strategy_id}/subscribe")
async def subscribe_strategy(
    strategy_id: uuid.UUID,
    follower_id: uuid.UUID,
    allocated_capital: float,
    risk_scale: float = 1.0,
    stop_drawdown: float = 0.15,
    max_order_allocation: float = 5000.0,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Subscribe follower copy trading account to a strategy.
    """
    success, err, sub = await SubscriptionManager.subscribe(
        db=db,
        follower_id=follower_id,
        strategy_id=strategy_id,
        allocated_capital=allocated_capital,
        risk_scale=risk_scale,
        stop_drawdown=stop_drawdown,
        max_order_allocation=max_order_allocation
    )
    if not success:
        raise HTTPException(status_code=400, detail=err)
    
    # Trigger broadcast alert to active WebSocket copy dashboard
    await broadcast_ws_event({
        "event": "copy_started",
        "payload": {
            "subscription_id": str(sub.id),
            "follower_id": str(follower_id),
            "strategy_id": str(strategy_id)
        }
    })
    
    return {"message": "Successfully subscribed to strategy", "subscription_id": str(sub.id)}

@router.post("/subscriptions/{subscription_id}/pause")
async def pause_copy(subscription_id: uuid.UUID, db: AsyncSession = Depends(get_db_session)):
    success, err = await SubscriptionManager.pause_copy(db, subscription_id)
    if not success:
        raise HTTPException(status_code=400, detail=err)
    await broadcast_ws_event({"event": "copy_paused", "payload": {"subscription_id": str(subscription_id)}})
    return {"message": "Replication paused."}

@router.post("/subscriptions/{subscription_id}/resume")
async def resume_copy(subscription_id: uuid.UUID, db: AsyncSession = Depends(get_db_session)):
    success, err = await SubscriptionManager.resume_copy(db, subscription_id)
    if not success:
        raise HTTPException(status_code=400, detail=err)
    await broadcast_ws_event({"event": "copy_resumed", "payload": {"subscription_id": str(subscription_id)}})
    return {"message": "Replication resumed."}

@router.post("/subscriptions/{subscription_id}/unsubscribe")
async def unsubscribe_strategy(subscription_id: uuid.UUID, db: AsyncSession = Depends(get_db_session)):
    success, err = await SubscriptionManager.unsubscribe(db, subscription_id)
    if not success:
        raise HTTPException(status_code=400, detail=err)
    await broadcast_ws_event({"event": "copy_stopped", "payload": {"subscription_id": str(subscription_id)}})
    return {"message": "Replication stopped and unsubscribed."}

@router.post("/strategies/{strategy_id}/replicate")
async def force_replicate_trade(
    strategy_id: uuid.UUID,
    symbol: str,
    side: str,
    qty: float,
    price: float,
    creator_capital: float = 100000.0,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Simulates a trade placement by creator and replicates it down to followers.
    """
    creator_trade = {
        "symbol": symbol,
        "side": side,
        "qty": qty,
        "price": price,
        "creator_capital": creator_capital
    }
    reports = await PortfolioReplicationEngine.replicate_trade(db, strategy_id, creator_trade)
    # Broadcast to channels
    for r in reports:
        await broadcast_ws_event({
            "event": "replicated_trade",
            "payload": r
        })
    return {"message": f"Processed trade replication for {len(reports)} accounts.", "reports": reports}

@router.post("/strategies/{strategy_id}/verify")
async def verify_and_snapshot_strategy(
    strategy_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session)
):
    """
    Triggers an audit review of strategy performance and generates an immutable snapshot.
    """
    try:
        snapshot = await PerformanceVerificationEngine.verify_and_snapshot(db, strategy_id)
        # Refresh leaderboard zset
        await LeaderboardEngine.refresh_leaderboard_cache(db)
        return {
            "message": "Strategy verified & performance snapshotted successfully.",
            "snapshot_id": str(snapshot.id),
            "historical_return": snapshot.historical_return,
            "sharpe_ratio": snapshot.sharpe_ratio,
            "verification_status": snapshot.verification_status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/creator/{creator_id}/dashboard")
async def get_creator_dashboard(creator_id: uuid.UUID, db: AsyncSession = Depends(get_db_session)):
    """
    Fetch analytics details for strategy publisher dashboard.
    """
    from sqlalchemy import select, func
    profile_stmt = select(CreatorProfile).where(CreatorProfile.id == creator_id)
    profile_res = await db.execute(profile_stmt)
    profile = profile_res.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Creator not found.")

    strat_stmt = select(Strategy).where(Strategy.creator_id == creator_id)
    strat_res = await db.execute(strat_stmt)
    strategies = strat_res.scalars().all()

    total_fees_retained = float(profile.total_assets_under_copy) * (profile.revenue_share_pct / 100.0) * 0.02 # mock billing estimate

    return {
        "creator_id": str(profile.id),
        "display_name": profile.display_name,
        "is_verified": profile.is_verified,
        "reputation_score": profile.reputation_score,
        "subscribers_count": profile.subscribers_count,
        "assets_under_copy": float(profile.total_assets_under_copy),
        "revenue_share_pct": profile.revenue_share_pct,
        "estimated_retention_payout": total_fees_retained,
        "managed_strategies": [{"id": str(s.id), "name": s.name, "status": s.status} for s in strategies]
    }

# --- Community Social Connections ---
@router.post("/discussions")
async def create_discussion(
    creator_id: uuid.UUID,
    title: str,
    content: str,
    strategy_id: Optional[uuid.UUID] = None,
    is_private: bool = False,
    db: AsyncSession = Depends(get_db_session)
):
    disc = await CommunityService.create_discussion(db, creator_id, title, content, strategy_id, is_private)
    return {"message": "Discussion created", "discussion_id": str(disc.id)}

@router.get("/discussions/{discussion_id}")
async def get_discussion(discussion_id: uuid.UUID, db: AsyncSession = Depends(get_db_session)):
    from sqlalchemy import select
    disc_stmt = select(CommunityDiscussion).where(CommunityDiscussion.id == discussion_id)
    disc_res = await db.execute(disc_stmt)
    disc = disc_res.scalar_one_or_none()
    if not disc:
        raise HTTPException(status_code=404, detail="Discussion thread not found.")
        
    comments = await CommunityService.get_discussion_comments(db, discussion_id)
    return {
        "id": str(disc.id),
        "title": disc.title,
        "content": disc.content,
        "created_at": disc.created_at,
        "comments": [{"id": str(c.id), "user_id": str(c.user_id), "content": c.content, "created_at": c.created_at} for c in comments]
    }

@router.post("/discussions/{discussion_id}/comments")
async def post_comment(
    discussion_id: uuid.UUID,
    user_id: uuid.UUID,
    content: str,
    db: AsyncSession = Depends(get_db_session)
):
    comment = await CommunityService.add_comment(db, discussion_id, user_id, content)
    return {"message": "Comment posted", "comment_id": str(comment.id)}

# --- WebSocket Channel Connections ---
@router.websocket("/ws")
async def websocket_marketplace(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            # Receive requests from client UI dashboard
            data = await websocket.receive_json()
            # Simple reply heartbeat check
            await websocket.send_json({"event": "pong", "timestamp": datetime.now(timezone.utc).isoformat()})
    except WebSocketDisconnect:
        active_connections.remove(websocket)

async def broadcast_ws_event(message: Dict[str, Any]):
    for conn in active_connections:
        try:
            await conn.send_json(message)
        except Exception:
            pass

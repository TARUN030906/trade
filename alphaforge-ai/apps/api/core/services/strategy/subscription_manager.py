import uuid
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.marketplace import Subscription, CopyTradingConfiguration, Strategy, CreatorProfile
from redis_client import redis_client

logger = logging.getLogger("subscription_manager")

class SubscriptionManager:
    """
    SubscriptionManager processes subscribing, pausing, resuming, and stopping copy trading instances.
    Publishes corresponding event logs to live Redis PubSub event streams.
    """

    @classmethod
    async def subscribe(
        cls,
        db: AsyncSession,
        follower_id: uuid.UUID,
        strategy_id: uuid.UUID,
        allocated_capital: float,
        risk_scale: float = 1.0,
        stop_drawdown: float = 0.15,
        max_order_allocation: float = 5000.0
    ) -> Tuple[bool, Optional[str], Optional[Subscription]]:
        # Check if strategy exists and is approved
        strat_stmt = select(Strategy).where(Strategy.id == strategy_id)
        strat_res = await db.execute(strat_stmt)
        strategy = strat_res.scalar_one_or_none()
        if not strategy:
            return False, "Strategy not found.", None
        if not strategy.is_published:
            return False, "Strategy is not published in the marketplace.", None

        # Check existing subscription
        exist_stmt = select(Subscription).where(
            Subscription.follower_id == follower_id,
            Subscription.strategy_id == strategy_id
        )
        exist_res = await db.execute(exist_stmt)
        existing = exist_res.scalar_one_or_none()
        if existing and existing.status in ("ACTIVE", "PAUSED"):
            return False, "You already have an active/paused subscription to this strategy.", None

        # Create Subscription
        now = datetime.now(timezone.utc)
        sub = Subscription(
            id=uuid.uuid4(),
            follower_id=follower_id,
            strategy_id=strategy_id,
            capital_allocation=allocated_capital,
            risk_scale=risk_scale,
            status="ACTIVE",
            last_billing_date=now,
            next_billing_date=now + timedelta(days=30)
        )
        db.add(sub)
        await db.flush()

        # Create corresponding Copy Trading Config boundaries
        config = CopyTradingConfiguration(
            id=uuid.uuid4(),
            subscription_id=sub.id,
            max_allocation=max_order_allocation,
            exposure_limits={"max_position_pct": 0.25}, # 25% single symbol Cap
            stop_copy_drawdown_pct=stop_drawdown,
            pause_copy_pnl=-500.0, # Pause if loss reaches $500
            emergency_stop=False
        )
        db.add(config)

        # Update Creators Subscriber Metric
        creator_stmt = select(CreatorProfile).where(CreatorProfile.id == strategy.creator_id)
        creator_res = await db.execute(creator_stmt)
        creator = creator_res.scalar_one_or_none()
        if creator:
            creator.subscribers_count += 1
            creator.total_assets_under_copy = float(creator.total_assets_under_copy) + allocated_capital

        await db.commit()
        await db.refresh(sub)
        await db.refresh(config)

        # Publish Subscription started event
        await cls._publish_event("copy_started", {
            "subscription_id": str(sub.id),
            "follower_id": str(follower_id),
            "strategy_id": str(strategy_id),
            "capital_allocated": float(allocated_capital),
            "risk_scale": risk_scale,
            "timestamp": now.isoformat()
        })

        return True, None, sub

    @classmethod
    async def pause_copy(cls, db: AsyncSession, subscription_id: uuid.UUID) -> Tuple[bool, Optional[str]]:
        stmt = select(Subscription).where(Subscription.id == subscription_id)
        res = await db.execute(stmt)
        sub = res.scalar_one_or_none()
        if not sub:
            return False, "Subscription not found."
            
        if sub.status != "ACTIVE":
            return False, f"Cannot pause a subscription that is {sub.status}."

        sub.status = "PAUSED"
        await db.commit()

        await cls._publish_event("copy_paused", {
            "subscription_id": str(sub.id),
            "follower_id": str(sub.follower_id),
            "strategy_id": str(sub.strategy_id),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        return True, None

    @classmethod
    async def resume_copy(cls, db: AsyncSession, subscription_id: uuid.UUID) -> Tuple[bool, Optional[str]]:
        stmt = select(Subscription).where(Subscription.id == subscription_id)
        res = await db.execute(stmt)
        sub = res.scalar_one_or_none()
        if not sub:
            return False, "Subscription not found."
            
        if sub.status != "PAUSED":
            return False, f"Cannot resume a subscription that is {sub.status}."

        sub.status = "ACTIVE"
        await db.commit()

        await cls._publish_event("copy_resumed", {
            "subscription_id": str(sub.id),
            "follower_id": str(sub.follower_id),
            "strategy_id": str(sub.strategy_id),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        return True, None

    @classmethod
    async def unsubscribe(cls, db: AsyncSession, subscription_id: uuid.UUID) -> Tuple[bool, Optional[str]]:
        stmt = select(Subscription).where(Subscription.id == subscription_id)
        res = await db.execute(stmt)
        sub = res.scalar_one_or_none()
        if not sub:
            return False, "Subscription not found."

        if sub.status == "STOPPED":
            return False, "Subscription already stopped."

        sub.status = "STOPPED"

        # Update Creators Subscriber Metric
        strat_stmt = select(Strategy).where(Strategy.id == sub.strategy_id)
        strat_res = await db.execute(strat_stmt)
        strategy = strat_res.scalar_one_or_none()
        if strategy:
            creator_stmt = select(CreatorProfile).where(CreatorProfile.id == strategy.creator_id)
            creator_res = await db.execute(creator_stmt)
            creator = creator_res.scalar_one_or_none()
            if creator:
                creator.subscribers_count = max(0, creator.subscribers_count - 1)
                creator.total_assets_under_copy = max(0.0, float(creator.total_assets_under_copy) - float(sub.capital_allocation))

        await db.commit()

        await cls._publish_event("copy_stopped", {
            "subscription_id": str(sub.id),
            "follower_id": str(sub.follower_id),
            "strategy_id": str(sub.strategy_id),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        return True, None

    @staticmethod
    async def _publish_event(event_type: str, payload: Dict[str, Any]) -> None:
        if redis_client:
            try:
                channel = "channel:subscriptions:events"
                msg_body = json.dumps({"event": event_type, "data": payload})
                await redis_client.publish(channel, msg_body)
            except Exception as e:
                logger.error(f"Failed to publish subscription event: {e}")

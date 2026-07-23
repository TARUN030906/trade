import uuid
import json
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional, Union
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_, update
from sqlalchemy.orm import selectinload

from core.models.replay import ReplaySession, ReplayBookmark, SimulationStateSnapshot
from core.models.timescaledb import Tick, OHLC, NewsTimeline, MarketEvent, OptionChainSnapshot, GreeksSnapshot, OISnapshot
from core.models.market_data import LiveTick, OHLCCandle
from core.services.replay_clock import SimulationClock, ReplayTimelineManager

logger = logging.getLogger(__name__)

# In-memory registry for active replay loops
# Contains session_id -> { "clock": SimulationClock, "timeline": ReplayTimelineManager, "task": asyncio.Task }
ACTIVE_REPLAYS: Dict[uuid.UUID, Dict[str, Any]] = {}

class HistoricalLoader:
    """HistoricalLoader fetches data from TimescaleDB and regular PostgreSQL tables between two timestamps."""
    def __init__(self, db: AsyncSession):
        self.db = db

    async def load_timeline_events(
        self, symbol: str, start_time: datetime, end_time: datetime
    ) -> List[Dict[str, Any]]:
        events: List[Dict[str, Any]] = []

        # 1. Fetch Ticks (Either from core.models.timescaledb.Tick or core.models.market_data.LiveTick)
        try:
            tick_stmt = select(Tick).where(
                and_(Tick.symbol == symbol, Tick.timestamp.between(start_time, end_time))
            )
            tick_res = await self.db.execute(tick_stmt)
            ticks = tick_res.scalars().all()
            for t in ticks:
                events.append({
                    "timestamp": t.timestamp,
                    "event_type": "replay:tick",
                    "data": {"symbol": t.symbol, "price": float(t.price), "volume": float(t.volume)}
                })
        except Exception as e:
            logger.debug(f"Failed to load regular Tick model, trying LiveTick: {e}")
            try:
                lt_stmt = select(LiveTick).where(
                    and_(LiveTick.instrument_id == uuid.UUID(symbol), LiveTick.timestamp.between(start_time, end_time))
                )
                lt_res = await self.db.execute(lt_stmt)
                lt_ticks = lt_res.scalars().all()
                for t in lt_ticks:
                    events.append({
                        "timestamp": t.timestamp,
                        "event_type": "replay:tick",
                        "data": t.to_dict()
                    })
            except Exception as ex:
                logger.warning(f"Failed loading ticks: {ex}")

        # 2. Fetch OHLC (Either from core.models.timescaledb.OHLC or core.models.market_data.OHLCCandle)
        try:
            ohlc_stmt = select(OHLC).where(
                and_(OHLC.symbol == symbol, OHLC.timestamp.between(start_time, end_time))
            )
            ohlc_res = await self.db.execute(ohlc_stmt)
            candles = ohlc_res.scalars().all()
            for c in candles:
                events.append({
                    "timestamp": c.timestamp,
                    "event_type": "replay:ohlc",
                    "data": {
                        "symbol": c.symbol,
                        "open": float(c.open),
                        "high": float(c.high),
                        "low": float(c.low),
                        "close": float(c.close),
                        "volume": float(c.volume)
                    }
                })
        except Exception as e:
            logger.debug(f"Failed to load regular OHLC model, trying OHLCCandle: {e}")
            try:
                lc_stmt = select(OHLCCandle).where(
                    and_(OHLCCandle.instrument_id == uuid.UUID(symbol), OHLCCandle.timestamp.between(start_time, end_time))
                )
                lc_res = await self.db.execute(lc_stmt)
                lc_candles = lc_res.scalars().all()
                for c in lc_candles:
                    events.append({
                        "timestamp": c.timestamp,
                        "event_type": "replay:ohlc",
                        "data": c.to_dict()
                    })
            except Exception as ex:
                logger.warning(f"Failed loading candles: {ex}")

        # 3. Load News Timeline
        try:
            news_stmt = select(NewsTimeline).where(NewsTimeline.timestamp.between(start_time, end_time))
            news_res = await self.db.execute(news_stmt)
            news = news_res.scalars().all()
            for n in news:
                events.append({
                    "timestamp": n.timestamp,
                    "event_type": "replay:news",
                    "data": {
                        "source": n.source,
                        "title": n.title,
                        "content": n.content,
                        "sentiment_score": float(n.sentiment_score)
                    }
                })
        except Exception as e:
            logger.warning(f"Failed loading news: {e}")

        # 4. Load Market Regime Events
        try:
            regime_stmt = select(MarketEvent).where(MarketEvent.timestamp.between(start_time, end_time))
            regime_res = await self.db.execute(regime_stmt)
            regimes = regime_res.scalars().all()
            for r in regimes:
                events.append({
                    "timestamp": r.timestamp,
                    "event_type": "replay:regime",
                    "data": {
                        "event_type": r.event_type,
                        "description": r.description,
                        "impact_level": r.impact_level
                    }
                })
        except Exception as e:
            logger.warning(f"Failed loading regime events: {e}")

        # Sort all timeline events chronologically
        events.sort(key=lambda x: x["timestamp"])
        return events


class ReplayPublisher:
    """ReplayPublisher broadcasts events to Redis PubSub for real-time WebSockets synchronization."""
    def __init__(self, redis_client: Optional[aioredis.Redis]):
        self.redis = redis_client

    async def publish_event(self, session_id: uuid.UUID, event_type: str, timestamp: datetime, data: Dict[str, Any]) -> None:
        if not self.redis:
            return
        channel = f"replay:channel:{session_id}"
        payload = {
            "session_id": str(session_id),
            "event_type": event_type,
            "virtual_timestamp": timestamp.isoformat(),
            "data": data
        }
        try:
            await self.redis.publish(channel, json.dumps(payload))
        except Exception as e:
            logger.warning(f"Failed to publish event on channel {channel}: {e}")


class CheckpointManager:
    """CheckpointManager captures and restores Simulation State Snapshots."""
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_checkpoint(
        self,
        session_id: uuid.UUID,
        virtual_timestamp: datetime,
        playback_speed: float,
        market_state: Optional[Dict[str, Any]] = None,
        technical_analysis_state: Optional[Dict[str, Any]] = None,
        pattern_state: Optional[Dict[str, Any]] = None,
        market_regime_state: Optional[Dict[str, Any]] = None,
        news_state: Optional[Dict[str, Any]] = None,
        portfolio_state: Optional[Dict[str, Any]] = None,
        strategy_state: Optional[Dict[str, Any]] = None,
        alert_state: Optional[Dict[str, Any]] = None,
        session_metadata: Optional[Dict[str, Any]] = None
    ) -> SimulationStateSnapshot:
        snapshot = SimulationStateSnapshot(
            session_id=session_id,
            virtual_timestamp=virtual_timestamp,
            playback_speed=playback_speed,
            market_state=market_state or {},
            technical_analysis_state=technical_analysis_state or {},
            pattern_state=pattern_state or {},
            market_regime_state=market_regime_state or {},
            news_state=news_state or {},
            portfolio_state=portfolio_state or {},
            strategy_state=strategy_state or {},
            alert_state=alert_state or {},
            session_metadata=session_metadata or {},
            created_at=datetime.utcnow().replace(tzinfo=timezone.utc)
        )
        self.db.add(snapshot)
        await self.db.flush()
        return snapshot

    async def restore_state(self, checkpoint_id: uuid.UUID) -> Optional[SimulationStateSnapshot]:
        stmt = select(SimulationStateSnapshot).where(SimulationStateSnapshot.id == checkpoint_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()


class BookmarkManager:
    """BookmarkManager adds and lists timeline bookmarks."""
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_bookmark(
        self, session_id: uuid.UUID, name: str, description: Optional[str], timestamp: datetime
    ) -> ReplayBookmark:
        bookmark = ReplayBookmark(
            session_id=session_id,
            name=name,
            description=description,
            timestamp=timestamp,
            created_at=datetime.utcnow().replace(tzinfo=timezone.utc)
        )
        self.db.add(bookmark)
        await self.db.flush()
        return bookmark

    async def list_bookmarks(self, session_id: uuid.UUID) -> List[ReplayBookmark]:
        stmt = select(ReplayBookmark).where(ReplayBookmark.session_id == session_id).order_by(ReplayBookmark.timestamp)
        res = await self.db.execute(stmt)
        return list(res.scalars().all())


class ReplayService:
    """Central service coordinate for Replay Loop, Controller, Session manager and state progression."""
    def __init__(self, db: AsyncSession, redis: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis
        self.loader = HistoricalLoader(db)
        self.publisher = ReplayPublisher(redis)
        self.checkpoints = CheckpointManager(db)
        self.bookmarks = BookmarkManager(db)

    async def create_session(
        self,
        workspace_id: uuid.UUID,
        name: str,
        start_time: datetime,
        end_time: datetime,
        created_by: uuid.UUID,
        speed: float = 1.0,
        additional_metadata: Optional[Dict[str, Any]] = None
    ) -> ReplaySession:
        session = ReplaySession(
            workspace_id=workspace_id,
            name=name,
            start_time=start_time,
            end_time=end_time,
            speed=speed,
            status="paused",
            virtual_time=start_time,
            created_by=created_by,
            additional_metadata=additional_metadata or {},
            created_at=datetime.utcnow().replace(tzinfo=timezone.utc),
            updated_at=datetime.utcnow().replace(tzinfo=timezone.utc)
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_session(self, session_id: uuid.UUID) -> Optional[ReplaySession]:
        stmt = select(ReplaySession).where(ReplaySession.id == session_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def control_clock(self, session_id: uuid.UUID, action: str, speed: Optional[Union[float, str]] = None, seek_to: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Handle play, pause, variable speed adjustment, seek operations, step forward, or backward on a replay session.
        """
        session = await self.get_session(session_id)
        if not session:
            raise ValueError("Replay session not found.")

        # Ensure active replay container entry exists
        if session_id not in ACTIVE_REPLAYS:
            # We initialize active replay details
            clock = SimulationClock(session.start_time, session.end_time, session.speed)
            if session.virtual_time:
                clock.seek_to(session.virtual_time)
            timeline = ReplayTimelineManager()
            
            # Load timeline events in background or during setup
            # For test convenience, we load standard events if matching symbol is passed in metadata
            symbol = session.additional_metadata.get("symbol", "NIFTY")
            events = await self.loader.load_timeline_events(symbol, session.start_time, session.end_time)
            timeline.add_events(events)

            ACTIVE_REPLAYS[session_id] = {
                "clock": clock,
                "timeline": timeline,
                "task": None
            }

        clock = ACTIVE_REPLAYS[session_id]["clock"]
        timeline = ACTIVE_REPLAYS[session_id]["timeline"]

        if action == "play":
            clock.play()
            session.status = "playing"
            # Start background async loop if it is not running
            if ACTIVE_REPLAYS[session_id]["task"] is None or ACTIVE_REPLAYS[session_id]["task"].done():
                ACTIVE_REPLAYS[session_id]["task"] = asyncio.create_task(self._execution_loop(session_id))
        elif action == "pause":
            clock.pause()
            session.status = "paused"
            if ACTIVE_REPLAYS[session_id]["task"]:
                ACTIVE_REPLAYS[session_id]["task"].cancel()
                ACTIVE_REPLAYS[session_id]["task"] = None
        elif action == "step_forward":
            clock.step_forward(5.0)
            timeline.seek_to(clock.virtual_time)
        elif action == "step_backward":
            clock.step_backward(5.0)
            timeline.seek_to(clock.virtual_time)
        elif action == "seek" and seek_to:
            clock.seek_to(seek_to)
            timeline.seek_to(clock.virtual_time)

        if speed is not None:
            clock.set_speed(speed)
            session.speed = clock.speed if isinstance(clock.speed, float) else 100.0

        session.virtual_time = clock.virtual_time
        session.updated_at = datetime.utcnow().replace(tzinfo=timezone.utc)
        self.db.add(session)
        await self.db.flush()

        return {
            "session_id": str(session.id),
            "status": clock.status,
            "virtual_time": clock.virtual_time.isoformat(),
            "playback_speed": str(clock.speed)
        }

    async def _execution_loop(self, session_id: uuid.UUID) -> None:
        """Background loop advancing time and publishing events."""
        try:
            while True:
                # Resolve instance from memory
                if session_id not in ACTIVE_REPLAYS:
                    break
                
                clock: SimulationClock = ACTIVE_REPLAYS[session_id]["clock"]
                timeline: ReplayTimelineManager = ACTIVE_REPLAYS[session_id]["timeline"]

                if clock.status != "playing":
                    break

                # Advance Virtual Time
                prev_time = clock.virtual_time
                if clock.speed == "max":
                    # Advancing maximum speed event-driven
                    next_time = timeline.get_next_event_time()
                    if next_time is None:
                        clock.seek_to(clock.end_time)
                        break
                    clock.seek_to(next_time)
                else:
                    clock.adv_time(time.time())

                curr_time = clock.virtual_time

                # Extract and publish all events that occurred in this interval
                events = timeline.get_events_up_to(curr_time)
                for ev in events:
                    await self.publisher.publish_event(
                        session_id=session_id,
                        event_type=ev["event_type"],
                        timestamp=ev["timestamp"],
                        data=ev["data"]
                    )
                
                # Check for simulation completion
                if clock.status == "completed":
                    # Publish finalization
                    await self.publisher.publish_event(
                        session_id=session_id,
                        event_type="replay:complete",
                        timestamp=clock.virtual_time,
                        data={"message": "Simulation completed."}
                    )
                    break

                if clock.speed != "max":
                    # Sleep short intervals for smooth playback
                    await asyncio.sleep(0.1)
                else:
                    # Non-blocking yield for event loop
                    await asyncio.sleep(0.001)

        except asyncio.CancelledError:
            logger.info(f"Replay execution loop cancelled for session: {session_id}")
        except Exception as e:
            logger.error(f"Error in execution loop for session {session_id}: {e}")

    async def branch_replay(self, checkpoint_id: uuid.UUID, branch_name: str, created_by: uuid.UUID) -> ReplaySession:
        """Create a new session starting from a saved checkpoint checkpoint."""
        checkpoint = await self.checkpoints.restore_state(checkpoint_id)
        if not checkpoint:
            raise ValueError("Checkpoint not found.")

        orig_session = await self.get_session(checkpoint.session_id)
        if not orig_session:
            raise ValueError("Original session not found.")

        # Create branched session
        branch_session = await self.create_session(
            workspace_id=orig_session.workspace_id,
            name=branch_name,
            start_time=orig_session.start_time,
            end_time=orig_session.end_time,
            created_by=created_by,
            speed=checkpoint.playback_speed,
            additional_metadata={
                "branched_from": str(checkpoint.session_id),
                "checkpoint_id": str(checkpoint_id),
                "symbol": orig_session.additional_metadata.get("symbol", "NIFTY")
            }
        )

        branch_session.virtual_time = checkpoint.virtual_timestamp
        self.db.add(branch_session)
        await self.db.flush()

        # Duplicate bookmarks up to checkpoint time
        stmt = select(ReplayBookmark).where(
            and_(ReplayBookmark.session_id == checkpoint.session_id, ReplayBookmark.timestamp <= checkpoint.virtual_timestamp)
        )
        res = await self.db.execute(stmt)
        bookmarks = res.scalars().all()
        for b in bookmarks:
            await self.bookmarks.create_bookmark(
                session_id=branch_session.id,
                name=b.name,
                description=b.description,
                timestamp=b.timestamp
            )

        return branch_session
import time  # Ensure time module functions are available

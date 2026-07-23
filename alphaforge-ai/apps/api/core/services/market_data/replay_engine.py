import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Callable, Optional, List
from uuid import UUID
from sqlalchemy.future import select
from database import get_sessionmaker
from core.models.market_data import LiveTick

logger = logging.getLogger(__name__)

class ReplayEngine:
    """
    Simulates real-time market feeds using historical tick data.
    Loads ticks sequentially from database and emits them matching original timeline paced speeds.
    """
    def __init__(self):
        self._replay_tasks: Dict[str, asyncio.Task] = {}
        self._async_session_maker = get_sessionmaker()

    async def start_replay(
        self,
        replay_id: str,
        instrument_id: UUID,
        symbol: str,
        exchange: str,
        start_time: datetime,
        end_time: datetime,
        speed_multiplier: float,
        on_tick_emit: Callable[[Dict[str, Any]], None]
    ):
        """
        Spawns a background task executing the historical playback engine stream.
        """
        if replay_id in self._replay_tasks:
            await self.stop_replay(replay_id)
            
        task = asyncio.create_task(
            self._replay_loop(
                replay_id, instrument_id, symbol, exchange, start_time, end_time, speed_multiplier, on_tick_emit
            )
        )
        self._replay_tasks[replay_id] = task
        logger.info(f"Replay task {replay_id} scaled on instrument {symbol} (speed {speed_multiplier}x).")

    async def stop_replay(self, replay_id: str):
        task = self._replay_tasks.pop(replay_id, None)
        if task:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            logger.info(f"Replay task {replay_id} stopped.")

    async def _replay_loop(
        self,
        replay_id: str,
        instrument_id: UUID,
        symbol: str,
        exchange: str,
        start_time: datetime,
        end_time: datetime,
        speed_multiplier: float,
        on_tick_emit: Callable[[Dict[str, Any]], None]
    ):
        try:
            # Query historical ticks from database partitioned table
            ticks: List[LiveTick] = []
            async with self._async_session_maker() as session:
                stmt = (
                    select(LiveTick)
                    .where(
                        LiveTick.instrument_id == instrument_id,
                        LiveTick.timestamp >= start_time,
                        LiveTick.timestamp <= end_time
                    )
                    .order_by(LiveTick.timestamp.asc())
                )
                result = await session.execute(stmt)
                ticks = result.scalars().all()

            if not ticks:
                logger.warning(f"No ticks available to replay for instrument {symbol} between {start_time} and {end_time}")
                return

            logger.info(f"Loaded {len(ticks)} ticks to replay for simulation run {replay_id}.")

            last_tick_time: Optional[datetime] = None
            
            for tick in ticks:
                # Calculate required sleep wait relative time difference
                if last_tick_time is not None:
                    delta_t = (tick.timestamp - last_tick_time).total_seconds()
                    # Apply speed multiplier scaling
                    sleep_duration = delta_t / speed_multiplier
                    if sleep_duration > 0.001:
                        await asyncio.sleep(sleep_duration)

                # Format tick record payload to feed client pipeline
                tick_payload = {
                    "provider": f"REPLAY_{replay_id}",
                    "symbol": symbol,
                    "exchange": exchange,
                    "timestamp": datetime.now(timezone.utc).isoformat(), # Map to current time to flow through real-time feeds
                    "last_price": tick.last_price,
                    "volume": tick.volume,
                    "bid_price": tick.bid_price,
                    "bid_qty": tick.bid_qty,
                    "ask_price": tick.ask_price,
                    "ask_qty": tick.ask_qty,
                }
                
                on_tick_emit(tick_payload)
                last_tick_time = tick.timestamp

            logger.info(f"Playback simulation {replay_id} completed successfully.")

        except asyncio.CancelledError:
            logger.info(f"Replay task {replay_id} was cancelled.")
        except Exception as e:
            logger.error(f"Exc in replay worker task {replay_id}: {str(e)}", exc_info=True)
        finally:
            if replay_id in self._replay_tasks:
                del self._replay_tasks[replay_id]

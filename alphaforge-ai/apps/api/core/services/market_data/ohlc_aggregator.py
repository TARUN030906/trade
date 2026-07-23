import json
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple
from uuid import UUID
from sqlalchemy import insert
from redis.asyncio import Redis

from database import get_sessionmaker
from core.models.market_data import OHLCCandle
from redis_client import get_redis_pool

logger = logging.getLogger(__name__)

# Map timeframes to duration in seconds
TIMEFRAMES_SEC = {
    "1s": 1,
    "5s": 5,
    "15s": 15,
    "30s": 30,
    "1m": 60,
    "3m": 180,
    "5m": 300,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "1d": 86400,
}

class OHLCAggregator:
    """
    Real-time OHLC Candle Aggregator.
    Aggregates incoming ticks into multiple timeframes (1s, 5s, 15s, 30s, 1m, 3m, 5m, 15m, 30m, 1h, 4h, 1d).
    Caches active candles in memory and Redis, publishes updates, and flushes closed candles in batches to TimescaleDB.
    """
    def __init__(self, batch_size: int = 500, flush_interval: float = 1.0):
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        
        # Memory store for active candles
        # Format: { (instrument_id, timeframe): { "timestamp", "open", "high", "low", "close", "volume", "last_tick_vol" } }
        self._active_candles: Dict[Tuple[UUID, str], Dict[str, Any]] = {}
        
        # Queue for closed candles to be inserted in database
        self._db_buffer: List[Dict[str, Any]] = []
        
        self._redis: Optional[Redis] = None
        self._async_session_maker = get_sessionmaker()
        self._flush_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()

    async def initialize(self):
        pool = get_redis_pool()
        self._redis = Redis(connection_pool=pool)
        self._flush_task = asyncio.create_task(self._periodic_flush_loop())
        logger.info("OHLCAggregator initialized and periodic flush loop started.")

    def _get_bucket_time(self, dt: datetime, timeframe: str) -> datetime:
        """
        Calculates the start slice of a timeframe bucket.
        """
        secs = TIMEFRAMES_SEC[timeframe]
        epoch = dt.timestamp()
        bucket_epoch = (epoch // secs) * secs
        return datetime.fromtimestamp(bucket_epoch, tz=timezone.utc)

    async def process_tick(self, tick: Dict[str, Any]):
        """
        Upgrades and aggregates candles for all configured timeframes using incoming tick updates.
        """
        try:
            inst_id = UUID(tick["instrument_id"])
            symbol = tick["symbol"]
            exchange = tick["exchange"]
            price = tick["last_price"]
            volume = tick["volume"]
            dt = datetime.fromisoformat(tick["timestamp"])
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)

            # Loop through all timeframes to aggregate tick details
            for timeframe in TIMEFRAMES_SEC.keys():
                bucket_time = self._get_bucket_time(dt, timeframe)
                key = (inst_id, timeframe)
                
                await self._aggregate_timeframe(key, symbol, exchange, bucket_time, price, volume, timeframe)
                
        except Exception as e:
            logger.error(f"Error aggregating OHLC candle from tick {tick.get('symbol')}: {str(e)}", exc_info=True)

    async def _aggregate_timeframe(
        self,
        key: Tuple[UUID, str],
        symbol: str,
        exchange: str,
        bucket_time: datetime,
        price: float,
        curr_total_volume: int,
        timeframe: str
    ):
        inst_id = key[0]
        active = self._active_candles.get(key)
        
        if active is None:
            # First tick for this candle
            self._active_candles[key] = {
                "timestamp": bucket_time,
                "open": price,
                "high": price,
                "low": price,
                "close": price,
                "volume": 0,  # Initialize relative candle volume
                "last_tick_vol": curr_total_volume
            }
            await self._publish_candle_update(symbol, exchange, timeframe, self._active_candles[key], inst_id, is_closed=False)
            return

        # Check if the tick belongs to a new time slice bucket
        if bucket_time > active["timestamp"]:
            # Close the current candle and queue for DB index write
            closed_candle = {
                "timestamp": active["timestamp"],
                "instrument_id": inst_id,
                "timeframe": timeframe,
                "open": active["open"],
                "high": active["high"],
                "low": active["low"],
                "close": active["close"],
                "volume": active["volume"],
            }
            
            async with self._lock:
                self._db_buffer.append(closed_candle)
            
            # Broadcast the close state
            await self._publish_candle_update(symbol, exchange, timeframe, active, inst_id, is_closed=True)
            
            # Start new candle bucket
            # Volume delta is difference between current total volume and last tick volume
            vol_delta = max(0, curr_total_volume - active["last_tick_vol"])
            self._active_candles[key] = {
                "timestamp": bucket_time,
                "open": price,
                "high": price,
                "low": price,
                "close": price,
                "volume": vol_delta,
                "last_tick_vol": curr_total_volume
            }
        else:
            # Update existing candle bucket details
            vol_delta = max(0, curr_total_volume - active["last_tick_vol"])
            active["high"] = max(active["high"], price)
            active["low"] = min(active["low"], price)
            active["close"] = price
            active["volume"] += vol_delta
            active["last_tick_vol"] = curr_total_volume
            
        # Publish update on cache/streams
        await self._publish_candle_update(symbol, exchange, timeframe, self._active_candles[key], inst_id, is_closed=False)

    async def _publish_candle_update(
        self,
        symbol: str,
        exchange: str,
        timeframe: str,
        candle_data: Dict[str, Any],
        inst_id: UUID,
        is_closed: bool
    ):
        if not self._redis:
            return

        payload = {
            "timestamp": candle_data["timestamp"].isoformat(),
            "instrument_id": str(inst_id),
            "symbol": symbol,
            "exchange": exchange,
            "timeframe": timeframe,
            "open": candle_data["open"],
            "high": candle_data["high"],
            "low": candle_data["low"],
            "close": candle_data["close"],
            "volume": candle_data["volume"],
            "is_closed": is_closed
        }

        # Cache active open/closed candles to REDIS
        redis_key = f"market:candle:{timeframe}:{exchange}:{symbol}"
        await self._redis.set(redis_key, json.dumps(payload), ex=172800)
        
        # Publish live updates to listeners
        await self._redis.publish("market:channel:candles", json.dumps(payload))

    async def flush_candles(self):
        """
        Flushes closed candles buffer to TimescaleDB.
        """
        to_flush = []
        async with self._lock:
            if not self._db_buffer:
                return
            to_flush = self._db_buffer
            self._db_buffer = []

        if not to_flush:
            return

        try:
            async with self._async_session_maker() as session:
                await session.execute(
                    insert(OHLCCandle),
                    to_flush
                )
                await session.commit()
            logger.debug(f"Flushed {len(to_flush)} closed candles to TimescaleDB.")
        except Exception as e:
            logger.error(f"Failed to flush {len(to_flush)} closed candles: {str(e)}", exc_info=True)

    async def _periodic_flush_loop(self):
        try:
            while True:
                await asyncio.sleep(self.flush_interval)
                await self.flush_candles()
        except asyncio.CancelledError:
            await self.flush_candles()
        except Exception as e:
            logger.error(f"Error in candle flush loop: {str(e)}", exc_info=True)

    async def stop(self):
        if self._flush_task:
            self._flush_task.cancel()
            try:
                await self._flush_task
            except asyncio.CancelledError:
                pass
            self._flush_task = None
            
        if self._redis:
            await self._redis.aclose()
            self._redis = None

import json
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from uuid import UUID
from sqlalchemy.future import select
from sqlalchemy import insert
from redis.asyncio import Redis

from database import get_sessionmaker
from core.models.market_data import Instrument, LiveTick
from redis_client import get_redis_pool

logger = logging.getLogger(__name__)

class TickProcessor:
    """
    High-performance real-time tick processor.
    Handles memory cache key resolution, writes updates to Redis cache,
    publishes Redis channel messages, and flushes tick records to TimescaleDB in batches.
    """
    def __init__(self, batch_size: int = 1000, flush_interval: float = 1.0):
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self._buffer: List[Dict[str, Any]] = []
        self._instrument_cache: Dict[str, UUID] = {}
        self._redis: Optional[Redis] = None
        self._async_session_maker = get_sessionmaker()
        self._flush_task: Optional[asyncio.Task] = None
        self._lock = asyncio.Lock()

    async def initialize(self):
        """
        Initializes redis bindings, caches existing instruments, and starts periodic flush loop.
        """
        pool = get_redis_pool()
        self._redis = Redis(connection_pool=pool)
        
        # Load instrument mappings to resolve symbols to DB UUID keys rapidly
        async with self._async_session_maker() as session:
            result = await session.execute(select(Instrument))
            instruments = result.scalars().all()
            for inst in instruments:
                key = f"{inst.exchange}:{inst.symbol}"
                self._instrument_cache[key] = inst.id
        
        logger.info(f"TickProcessor initialised. Cached {len(self._instrument_cache)} instruments.")
        self._flush_task = asyncio.create_task(self._periodic_flush_loop())

    async def get_instrument_id(self, exchange: str, symbol: str) -> Optional[UUID]:
        key = f"{exchange}:{symbol}"
        if key in self._instrument_cache:
            return self._instrument_cache[key]
            
        # If missing in cache, search or dynamically register it in database
        async with self._async_session_maker() as session:
            # Query db
            stmt = select(Instrument).where(Instrument.exchange == exchange, Instrument.symbol == symbol)
            res = await session.execute(stmt)
            inst = res.scalar_one_or_none()
            if inst:
                self._instrument_cache[key] = inst.id
                return inst.id
            
            # Auto-register new instrument to support runtime mock feeds
            new_inst = Instrument(
                symbol=symbol,
                exchange=exchange,
                instrument_type="EQUITY" if exchange == "NSE" else "NASDAQ_EQUITY",
                tick_size=0.05,
                lot_size=1,
                is_active=True
            )
            session.add(new_inst)
            await session.commit()
            await session.refresh(new_inst)
            
            self._instrument_cache[key] = new_inst.id
            logger.info(f"Registered new instrument dynamically: {key} -> {new_inst.id}")
            return new_inst.id

    async def process_tick(self, normalized_tick: Dict[str, Any]):
        """
        Accepts a normalized & validated tick structure.
        Resolves instrument ID, registers update in Redis cache, publishes to stream, and queues for db batch.
        """
        try:
            exchange = normalized_tick["exchange"]
            symbol = normalized_tick["symbol"]
            inst_id = await self.get_instrument_id(exchange, symbol)
            
            if not inst_id:
                logger.error(f"Cannot resolve Instrument ID for {exchange}:{symbol}")
                return

            # Augment payload with database ID
            normalized_tick["instrument_id"] = inst_id
            
            # Serialize for Redis storage & PubSub stream
            tick_data = {
                "timestamp": normalized_tick["timestamp"].isoformat(),
                "instrument_id": str(inst_id),
                "symbol": symbol,
                "exchange": exchange,
                "last_price": normalized_tick["last_price"],
                "volume": normalized_tick["volume"],
                "bid_price": normalized_tick["bid_price"],
                "bid_qty": normalized_tick["bid_qty"],
                "ask_price": normalized_tick["ask_price"],
                "ask_qty": normalized_tick["ask_qty"],
            }
            
            # Push details to Redis memory cache & PubSub channel
            if self._redis:
                redis_key = f"market:tick:{exchange}:{symbol}"
                # Save latest tick cache state (expire in 2 days)
                await self._redis.set(redis_key, json.dumps(tick_data), ex=172800)
                # Broadcast on pubsub channel
                await self._redis.publish("market:channel:ticks", json.dumps(tick_data))

            # Queue for database hypertable batch insert
            async with self._lock:
                self._buffer.append({
                    "timestamp": normalized_tick["timestamp"],
                    "instrument_id": inst_id,
                    "last_price": normalized_tick["last_price"],
                    "volume": normalized_tick["volume"],
                    "bid_price": normalized_tick["bid_price"],
                    "bid_qty": normalized_tick["bid_qty"],
                    "ask_price": normalized_tick["ask_price"],
                    "ask_qty": normalized_tick["ask_qty"],
                })
                
                if len(self._buffer) >= self.batch_size:
                    # Trigger async task to flush immediately (let flush task execute asynchronously)
                    asyncio.create_task(self.flush_ticks())
                    
        except Exception as e:
            logger.error(f"Error processing tick for {normalized_tick.get('symbol')}: {str(e)}", exc_info=True)

    async def flush_ticks(self):
        """
        Bulk flushes queued ticks to TimescaleDB.
        """
        to_flush = []
        async with self._lock:
            if not self._buffer:
                return
            to_flush = self._buffer
            self._buffer = []

        if not to_flush:
            return

        try:
            async with self._async_session_maker() as session:
                # Use insert statement with bindparam values for extreme speed
                await session.execute(
                    insert(LiveTick),
                    to_flush
                )
                await session.commit()
            logger.debug(f"Successfully flushed {len(to_flush)} ticks to database.")
        except Exception as e:
            logger.error(f"Failed to flush {len(to_flush)} ticks to database: {str(e)}", exc_info=True)

    async def _periodic_flush_loop(self):
        """
        Background task to flush buffer to database periodically.
        """
        try:
            while True:
                await asyncio.sleep(self.flush_interval)
                await self.flush_ticks()
        except asyncio.CancelledError:
            # Final flush before exit
            await self.flush_ticks()
        except Exception as e:
            logger.error(f"Error in tick flush loop: {str(e)}", exc_info=True)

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

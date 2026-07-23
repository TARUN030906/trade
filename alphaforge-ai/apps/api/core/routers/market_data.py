import json
import logging
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db_session
from core.models.market_data import Instrument, LiveTick, OHLCCandle
from core.dependencies.auth import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/market-data", tags=["Market Data"])

# We will declare a global feed manager reference which will be initialized in main.py startup events
feed_manager_instance = None

def get_feed_manager():
    global feed_manager_instance
    if feed_manager_instance is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Market Data Feed pipeline is not running."
        )
    return feed_manager_instance

class InstrumentCreateSchema(BaseModel):
    symbol: str
    exchange: str
    name: Optional[str] = None
    instrument_type: str = "EQUITY"
    tick_size: float = 0.05
    lot_size: int = 1

class HistoricalQuerySchema(BaseModel):
    instrument_id: UUID
    timeframe: Optional[str] = None # If None, retrieve ticks; else retrieve candles
    start_time: datetime
    end_time: datetime
    limit: int = Field(default=500, le=5000)

class ReplayRequestSchema(BaseModel):
    replay_id: str
    instrument_id: UUID
    symbol: str
    exchange: str
    start_time: datetime
    end_time: datetime
    speed_multiplier: float = 1.0


@router.get("/instruments")
async def list_instruments(
    q: Optional[str] = Query(None, description="Search symbol queries"),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Search and retrieve instrument definitions.
    """
    stmt = select(Instrument)
    if q:
        stmt = stmt.where(Instrument.symbol.ilike(f"%{q}%") | Instrument.name.ilike(f"%{q}%"))
    
    result = await db.execute(stmt)
    instruments = result.scalars().all()
    return [inst.to_dict() for inst in instruments]


@router.post("/instruments", status_code=status.HTTP_201_CREATED)
async def create_instrument(
    payload: InstrumentCreateSchema,
    db: AsyncSession = Depends(get_db_session),
    current_user = Depends(get_current_active_user)
):
    """
    Register a new financial instrument metadata (admin/auth restricted).
    """
    # Check if duplicate symbol/exchange registration exists
    stmt = select(Instrument).where(Instrument.symbol == payload.symbol.upper(), Instrument.exchange == payload.exchange.upper())
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Instrument already exists.")

    new_inst = Instrument(
        symbol=payload.symbol.upper(),
        exchange=payload.exchange.upper(),
        name=payload.name,
        instrument_type=payload.instrument_type.upper(),
        tick_size=payload.tick_size,
        lot_size=payload.lot_size,
    )
    db.add(new_inst)
    await db.commit()
    await db.refresh(new_inst)
    
    # Synchronize the feed manager dynamic instrument cache if running
    fm = None
    try:
        fm = get_feed_manager()
    except Exception:
        pass
    if fm:
        key = f"{new_inst.exchange}:{new_inst.symbol}"
        fm.tick_processor._instrument_cache[key] = new_inst.id
        
    return new_inst.to_dict()


@router.get("/history")
async def fetch_history(
    instrument_id: UUID = Query(...),
    timeframe: Optional[str] = Query(None, description="OHLC timeframe e.g. 1m, 5m, 1h. Omit for live ticks history"),
    start_time: datetime = Query(...),
    end_time: datetime = Query(...),
    limit: int = Query(500, le=5000),
    db: AsyncSession = Depends(get_db_session)
):
    """
    Query historical TimescaleDB ticks or candle aggregates for charting/backtesting modules.
    """
    if timeframe:
        # Fetch candle arrays
        stmt = (
            select(OHLCCandle)
            .where(
                OHLCCandle.instrument_id == instrument_id,
                OHLCCandle.timeframe == timeframe,
                OHLCCandle.timestamp >= start_time,
                OHLCCandle.timestamp <= end_time
            )
            .order_by(OHLCCandle.timestamp.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        candles = result.scalars().all()
        # Return in sorted order (ascending)
        return [c.to_dict() for c in reversed(candles)]
    else:
        # Fetch raw ticks history
        stmt = (
            select(LiveTick)
            .where(
                LiveTick.instrument_id == instrument_id,
                LiveTick.timestamp >= start_time,
                LiveTick.timestamp <= end_time
            )
            .order_by(LiveTick.timestamp.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        ticks = result.scalars().all()
        return [t.to_dict() for t in reversed(ticks)]


@router.get("/health")
async def get_health(fm = Depends(get_feed_manager)):
    """
    Exposes processing latency queues statistics for health monitoring widgets.
    """
    return fm.health_monitor.get_health_report()


@router.post("/replay")
async def start_historical_replay(
    payload: ReplayRequestSchema,
    fm = Depends(get_feed_manager),
    current_user = Depends(get_current_active_user)
):
    """
    Triggers simulated replay feeds that stream ticks backwards through the pipeline.
    """
    fm.start_replay_feed(
        replay_id=payload.replay_id,
        instrument_id=payload.instrument_id,
        symbol=payload.symbol,
        exchange=payload.exchange,
        start_time=payload.start_time,
        end_time=payload.end_time,
        speed_multiplier=payload.speed_multiplier
    )
    return {"status": "started", "replay_id": payload.replay_id}


@router.websocket("/stream")
async def websocket_endpoint(
    websocket: WebSocket,
    fm = Depends(get_feed_manager)
):
    """
    WebSocket streaming endpoint.
    Handles real-time JSON subscription requests and relays ticks/candles.
    """
    await fm.streaming_engine.register(websocket)
    try:
        while True:
            # Client WebSocket read text loop
            text_data = await websocket.receive_text()
            await fm.streaming_engine.handle_message(websocket, text_data)
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket connection execution error: {str(e)}")
    finally:
        await fm.streaming_engine.unregister(websocket)

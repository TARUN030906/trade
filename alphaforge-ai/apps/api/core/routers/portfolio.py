import asyncio
import json
import logging
from typing import Dict, List, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query
from pydantic import BaseModel

from ..services.portfolio.models import PortfolioSnapshot, PaperOrder, OrderSide, OrderType, OrderStatus, AssetType
from ..services.portfolio.manager import PortfolioManager
from ..services.portfolio.timeline import PortfolioTimelineManager

router = APIRouter(prefix="/portfolio", tags=["portfolio"])
logger = logging.getLogger("portfolio_router")

# Shared state active managers
portfolios: Dict[str, PortfolioManager] = {}
timeline = PortfolioTimelineManager()

DEFAULT_PORTFOLIO_ID = "default_portfolio"
DEFAULT_WORKSPACE_ID = "default_workspace"

# Initialize default portfolio on load
if DEFAULT_PORTFOLIO_ID not in portfolios:
    portfolios[DEFAULT_PORTFOLIO_ID] = PortfolioManager(
        id=DEFAULT_PORTFOLIO_ID,
        workspace_id=DEFAULT_WORKSPACE_ID,
        initial_cash=100000.0
    )
    # Save initial snapshot
    init_snap = portfolios[DEFAULT_PORTFOLIO_ID].generate_snapshot()
    timeline.save_snapshot(init_snap)

class OrderRequest(BaseModel):
    symbol: str
    asset_type: AssetType
    side: OrderSide
    type: OrderType
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    strike: Optional[float] = None
    expiry: Optional[str] = None

@router.get("/snapshot", response_model=PortfolioSnapshot)
async def get_portfolio_snapshot(portfolio_id: str = DEFAULT_PORTFOLIO_ID):
    if portfolio_id not in portfolios:
        # Auto-create if requested
        portfolios[portfolio_id] = PortfolioManager(
            id=portfolio_id,
            workspace_id=DEFAULT_WORKSPACE_ID,
            initial_cash=100000.0
        )
    
    manager = portfolios[portfolio_id]
    snap = manager.generate_snapshot()
    timeline.save_snapshot(snap)
    return snap

@router.post("/order")
async def place_paper_order(req: OrderRequest, portfolio_id: str = DEFAULT_PORTFOLIO_ID):
    if portfolio_id not in portfolios:
        raise HTTPException(status_code=404, detail="Portfolio not found")
        
    manager = portfolios[portfolio_id]
    
    # Generate mock base price if not specified for market order validation
    base_price = req.price if req.price else 150.0
    
    import uuid
    order = PaperOrder(
        id=str(uuid.uuid4()),
        portfolio_id=portfolio_id,
        symbol=req.symbol,
        asset_type=req.asset_type,
        side=req.side,
        type=req.type,
        quantity=req.quantity,
        price=req.price,
        stop_price=req.stop_price,
        strike=req.strike,
        expiry=req.expiry
    )
    
    success, err = manager.execute_order(order, base_price)
    if not success:
         raise HTTPException(status_code=400, detail=err)
         
    # Save snapshot updates
    snap = manager.generate_snapshot()
    timeline.save_snapshot(snap)
    
    return {"status": "SUCCESS", "order_id": order.id, "order_status": order.status.value}

@router.delete("/order/{order_id}")
async def cancel_paper_order(order_id: str, portfolio_id: str = DEFAULT_PORTFOLIO_ID):
    if portfolio_id not in portfolios:
        raise HTTPException(status_code=404, detail="Portfolio not found")
        
    manager = portfolios[portfolio_id]
    success, err = manager.order_service.cancel_order(order_id)
    if not success:
        raise HTTPException(status_code=400, detail=err)
        
    # Save snapshot updates
    snap = manager.generate_snapshot()
    timeline.save_snapshot(snap)
    
    return {"status": "SUCCESS", "message": f"Order {order_id} cancelled"}

@router.get("/history", response_model=List[PortfolioSnapshot])
async def get_portfolio_history(portfolio_id: str = DEFAULT_PORTFOLIO_ID, limit: int = 100):
    snaps = timeline.get_snapshots_history(portfolio_id, limit)
    # If no history exists yet, generate initial
    if not snaps and portfolio_id in portfolios:
        snap = portfolios[portfolio_id].generate_snapshot()
        timeline.save_snapshot(snap)
        snaps.append(snap)
    return snaps

@router.websocket("/stream/{portfolio_id}")
async def stream_portfolio_updates(websocket: WebSocket, portfolio_id: str):
    await websocket.accept()
    
    # Check if redis client is configuration-active
    redis_active = (timeline.redis_client is not None)
    
    if redis_active:
        pubsub = timeline.redis_client.pubsub()
        pubsub.subscribe(f"channel:portfolio:{portfolio_id}")
        
        try:
            # Emit immediate initial snapshot
            if portfolio_id in portfolios:
                init_snap = portfolios[portfolio_id].generate_snapshot()
                await websocket.send_text(init_snap.model_dump_json())
            
            while True:
                # Non-blocking get message loop
                msg = pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if msg and msg.get("data"):
                    await websocket.send_text(msg["data"])
                await asyncio.sleep(0.1)
        except WebSocketDisconnect:
            pubsub.unsubscribe(f"channel:portfolio:{portfolio_id}")
        except Exception as e:
            logger.error(f"WebSocket diagnostics exceptions: {e}")
        finally:
            try:
                pubsub.close()
            except Exception:
                pass
    else:
        # Fallback polling loop when redis broker is not reachable
        try:
            while True:
                if portfolio_id in portfolios:
                    snap = portfolios[portfolio_id].generate_snapshot()
                    # Perform mock pricing fluctuation so dashboard looks alive in websocket stream
                    for sym in list(portfolios[portfolio_id].position_mgr.positions.keys()):
                        import random
                        current_price = portfolios[portfolio_id].position_mgr.positions[sym].market_price
                        new_price = current_price * (1.0 + random.uniform(-0.001, 0.001))
                        portfolios[portfolio_id].process_market_tick(sym, new_price)
                        
                    await websocket.send_text(snap.model_dump_json())
                await asyncio.sleep(2.0)
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"Fallback WebSocket exception logged: {e}")

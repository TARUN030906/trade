import json
import logging
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import redis.asyncio as aioredis

from .models import OMSOrder, OrderRequest, ExecutionReport, OrderStatus, OrderType, OrderSide, SimulationSettings
from .validation import ValidationEngine
from .simulator import ExecutionSimulator
from .router import OrderRouter

logger = logging.getLogger("oms_manager")

class OrderManager:
    """
    Core OMS coordinator. Manages placements, order state transitions,
    active vs historical lookups, and registers standardized execution reports.
    """
    def __init__(self, redis_url: Optional[str] = None):
        self.active_orders: Dict[str, OMSOrder] = {}
        self.historical_orders: Dict[str, OMSOrder] = {}
        self.execution_reports: List[ExecutionReport] = []
        
        self.simulator = ExecutionSimulator()
        self.validator = ValidationEngine()
        self.router = OrderRouter(self.simulator)
        
        # Redis setup
        self.redis_url = redis_url
        self.redis_client: Optional[aioredis.Redis] = None
        if redis_url:
            self.redis_client = aioredis.from_url(redis_url)

    async def close(self):
        if self.redis_client:
            await self.redis_client.aclose()

    async def place_order(
        self,
        req: OrderRequest,
        portfolio_cash: float,
        current_positions: Dict,
        current_price: float,
        reference_price: Optional[float] = None
    ) -> Tuple[bool, Optional[str], ExecutionReport]:
        """
        Coordinates order validations, routes execution paths, compiles reports,
        and triggers notifications of status changes.
        """
        order_id = str(uuid.uuid4())
        
        order = OMSOrder(
            id=order_id,
            portfolio_id=req.portfolio_id,
            symbol=req.symbol,
            asset_type=req.asset_type,
            side=req.side,
            type=req.type,
            quantity=req.quantity,
            remaining_quantity=req.quantity,
            price=req.price,
            stop_price=req.stop_price,
            time_in_force=req.time_in_force,
            trailing_amount=req.trailing_amount,
            trailing_percent=req.trailing_percent,
            take_profit_price=req.take_profit_price,
            stop_loss_price=req.stop_loss_price,
            parent_order_id=req.parent_order_id,
            other_order_id=req.other_order_id,
            broker_id=req.broker_id,
            status=OrderStatus.PENDING_VALIDATION
        )
        
        # Apply validation logic
        valid, err_msg = self.validator.validate_order(
            order, portfolio_cash, current_positions, current_price, reference_price
        )
        
        if not valid:
            order.status = OrderStatus.REJECTED
            order.reject_reason = err_msg
            self.historical_orders[order.id] = order
            
            report = ExecutionReport(
                execution_id=f"rejected_{uuid.uuid4().hex[:6]}",
                order_id=order.id,
                portfolio_id=order.portfolio_id,
                broker_id=order.broker_id,
                instrument=order.symbol,
                order_type=order.type,
                side=order.side,
                requested_quantity=order.quantity,
                filled_quantity=0.0,
                remaining_quantity=order.quantity,
                average_fill_price=0.0,
                last_fill_price=0.0,
                status=OrderStatus.REJECTED,
                validation_results={"error": err_msg},
                timestamp=datetime.utcnow()
            )
            self.execution_reports.append(report)
            await self._publish_execution_report(report)
            return False, err_msg, report

        # Order is validated successfully
        order.status = OrderStatus.VALIDATED
        self.active_orders[order_id] = order
        
        # Route logic
        report = await self.router.route_place_order(order, current_price)
        self.execution_reports.append(report)
        
        # If order completed (filled/cancelled/failed)
        if order.status in (OrderStatus.FILLED, OrderStatus.CANCELLED, OrderStatus.FAILED, OrderStatus.REJECTED):
            if order_id in self.active_orders:
                del self.active_orders[order_id]
            self.historical_orders[order_id] = order
            
        await self._publish_execution_report(report)
        return True, None, report

    async def cancel_order(self, order_id: str) -> Tuple[bool, Optional[str], Optional[ExecutionReport]]:
        """Cancels an active queued or submitted order."""
        order = self.active_orders.get(order_id)
        if not order:
            return False, "Order is not active or already finalized", None

        report = await self.router.route_cancel_order(order)
        self.execution_reports.append(report)
        
        if order_id in self.active_orders:
            del self.active_orders[order_id]
        self.historical_orders[order_id] = order
        
        await self._publish_execution_report(report)
        return True, None, report

    async def process_market_tick(
        self,
        symbol: str,
        current_price: float,
        bid_price: Optional[float] = None,
        ask_price: Optional[float] = None
    ) -> List[ExecutionReport]:
        """
        Receives real-time prices & updates active stop/limit/trailing orders.
        Fills triggered simulation executions.
        """
        triggered_reports = []
        for order_id, order in list(self.active_orders.items()):
            if order.symbol != symbol:
                continue
                
            report = await self.router.route_place_order(order, current_price, bid_price, ask_price)
            if report.filled_quantity > 0.0 or order.status in (OrderStatus.FILLED, OrderStatus.FAILED, OrderStatus.CANCELLED):
                self.execution_reports.append(report)
                
                # Check status
                if order.status in (OrderStatus.FILLED, OrderStatus.FAILED, OrderStatus.CANCELLED):
                    if order_id in self.active_orders:
                        del self.active_orders[order_id]
                    self.historical_orders[order_id] = order
                    
                await self._publish_execution_report(report)
                triggered_reports.append(report)
                
        return triggered_reports

    async def _publish_execution_report(self, report: ExecutionReport):
        """Sends Redis PubSub execution report message events."""
        if not self.redis_client:
            return
            
        try:
            channel = f"channel:oms:executions"
            payload = report.model_dump_json()
            await self.redis_client.publish(channel, payload)
        except Exception as e:
            logger.error(f"Failed to publish execution report via Redis: {e}")
            
    def get_active_orders(self, portfolio_id: Optional[str] = None) -> List[OMSOrder]:
        orders = list(self.active_orders.values())
        if portfolio_id:
            return [o for o in orders if o.portfolio_id == portfolio_id]
        return orders

    def get_historical_orders(self, portfolio_id: Optional[str] = None) -> List[OMSOrder]:
        orders = list(self.historical_orders.values())
        if portfolio_id:
            return [o for o in orders if o.portfolio_id == portfolio_id]
        return orders

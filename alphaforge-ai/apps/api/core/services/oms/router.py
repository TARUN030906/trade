import uuid
import time
from datetime import datetime
from typing import Optional
from .models import OMSOrder, ExecutionReport, OrderStatus, OrderType, OrderSide
from .broker import BrokerRegistry
from .simulator import ExecutionSimulator

class OrderRouter:
    """
    Directs outgoing order operations.
    Determines whether execution maps through the low-latency simulator
    or down to registered adapters in the BrokerRegistry.
    """
    def __init__(self, simulator: ExecutionSimulator):
        self.simulator = simulator
        self.registry = BrokerRegistry()

    async def route_place_order(
        self,
        order: OMSOrder,
        current_price: float,
        bid_price: Optional[float] = None,
        ask_price: Optional[float] = None
    ) -> ExecutionReport:
        # Check if simulator is active
        if self.simulator.settings.enabled:
            # Latency delay simulator
            await self.simulator.simulate_execution_delay()
            
            # Default spreads fallback
            bid = bid_price or current_price * 0.999
            ask = ask_price or current_price * 1.001
            
            # Run logic
            filled_qty, fill_price, slippage, comm = self.simulator.simulate_fill(
                order, current_price, bid, ask
            )
            
            # Update order remaining quantities
            if filled_qty > 0.0:
                order.filled_quantity += filled_qty
                order.remaining_quantity -= filled_qty
                if order.remaining_quantity <= 0.0:
                    order.status = OrderStatus.FILLED
                else:
                    order.status = OrderStatus.PARTIALLY_FILLED
            else:
                # If market order triggers, it always fills at prevailing price under simulator
                if order.type == OrderType.MARKET:
                    order.filled_quantity = order.quantity
                    order.remaining_quantity = 0.0
                    order.status = OrderStatus.FILLED
                    fill_price = current_price
                    filled_qty = order.quantity
                    comm = order.quantity * fill_price * (self.simulator.settings.fee_rate_pct / 100.0)
                else:
                    # Non-triggered limit orders go to SUBMITTED status (waiting on ticks)
                    order.status = OrderStatus.SUBMITTED
            
            exec_id = f"exec_sim_{uuid.uuid4().hex[:6]}"
            
            return ExecutionReport(
                execution_id=exec_id,
                order_id=order.id,
                portfolio_id=order.portfolio_id,
                broker_id="simulated_broker",
                instrument=order.symbol,
                order_type=order.type,
                side=order.side,
                requested_quantity=order.quantity,
                filled_quantity=filled_qty,
                remaining_quantity=order.remaining_quantity,
                average_fill_price=fill_price if filled_qty > 0.0 else 0.0,
                last_fill_price=fill_price,
                slippage=slippage,
                commission=comm,
                fees=comm * 0.1, # Regulatory exchange fees
                status=order.status,
                timestamp=datetime.utcnow()
            )
        else:
            # Route to live registered Broker Adapter
            broker = self.registry.get_broker(order.broker_id)
            if not broker:
                # Fallback to MockBroker if requested target doesn't exist
                broker = self.registry.get_broker("mock_broker")
                if not broker:
                    raise ValueError(f"No valid broker adapter registered for '{order.broker_id}'")
            
            report = await broker.place_order(order, current_price)
            return report

    async def route_cancel_order(self, order: OMSOrder) -> ExecutionReport:
        if self.simulator.settings.enabled:
            await self.simulator.simulate_execution_delay()
            order.status = OrderStatus.CANCELLED
            
            return ExecutionReport(
                execution_id=f"exec_cancel_{uuid.uuid4().hex[:6]}",
                order_id=order.id,
                portfolio_id=order.portfolio_id,
                broker_id="simulated_broker",
                instrument=order.symbol,
                order_type=order.type,
                side=order.side,
                requested_quantity=order.quantity,
                filled_quantity=0.0,
                remaining_quantity=order.remaining_quantity,
                average_fill_price=0.0,
                last_fill_price=0.0,
                status=OrderStatus.CANCELLED,
                timestamp=datetime.utcnow()
            )
        else:
            broker = self.registry.get_broker(order.broker_id)
            if not broker:
                # Fallback
                broker = self.registry.get_broker("mock_broker")
                if not broker:
                    raise ValueError(f"No broker adapter registered for target '{order.broker_id}'")
            
            report = await broker.cancel_order(order)
            return report

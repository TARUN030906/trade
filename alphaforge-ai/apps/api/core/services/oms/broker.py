from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import uuid
import time
from datetime import datetime
from .models import OMSOrder, ExecutionReport, OrderStatus, OrderType, OrderSide, FillEvent

class BrokerInterface(ABC):
    """
    Abstract interface defining interaction layers for execution brokers.
    All broker adapters must extend this target.
    """
    @abstractmethod
    async def connect(self) -> bool:
        pass

    @abstractmethod
    async def place_order(self, order: OMSOrder, current_price: float) -> ExecutionReport:
        pass

    @abstractmethod
    async def cancel_order(self, order: OMSOrder) -> ExecutionReport:
        pass

    @abstractmethod
    async def get_health(self) -> Dict:
        pass


class MockBroker(BrokerInterface):
    """
    Fully functional Mock Broker executing mock transactions for testing,
    sandboxing, and simulation.
    """
    def __init__(self, broker_id: str = "mock_broker"):
        self.broker_id = broker_id
        self.connected = False
        self.latency_sim_ms = 100

    async def connect(self) -> bool:
        self.connected = True
        return True

    async def place_order(self, order: OMSOrder, current_price: float) -> ExecutionReport:
        start_time = time.perf_counter()
        
        # Simulating broker communication delay
        await asyncio_sleep_ms(self.latency_sim_ms)
        
        # For mock broker, standard executions matches instantly inside the broker
        # unless it is a limit order that hasn't triggered yet.
        # But wait! For limit orders, we let OMS OrderManager match it via market ticks
        # and simply issue the execute orders to the broker.
        # So: if Market order: fill completely.
        # if Limit order: check if price triggers. If not, mark as submitted.
        latency = (time.perf_counter() - start_time) * 1000.0
        
        exec_id = f"exec_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        
        if order.type == OrderType.MARKET:
            order.status = OrderStatus.FILLED
            order.filled_quantity = order.quantity
            order.remaining_quantity = 0.0
            avg_price = current_price
        else:
            order.status = OrderStatus.SUBMITTED
            avg_price = 0.0
            
        return ExecutionReport(
            execution_id=exec_id,
            order_id=order.id,
            portfolio_id=order.portfolio_id,
            broker_id=self.broker_id,
            instrument=order.symbol,
            order_type=order.type,
            side=order.side,
            requested_quantity=order.quantity,
            filled_quantity=order.filled_quantity,
            remaining_quantity=order.remaining_quantity,
            average_fill_price=avg_price,
            last_fill_price=avg_price,
            status=order.status,
            execution_latency_ms=latency
        )

    async def cancel_order(self, order: OMSOrder) -> ExecutionReport:
        start_time = time.perf_counter()
        await asyncio_sleep_ms(self.latency_sim_ms)
        latency = (time.perf_counter() - start_time) * 1000.0
        
        order.status = OrderStatus.CANCELLED
        
        return ExecutionReport(
            execution_id=f"exec_cancel_{uuid.uuid4().hex[:6]}",
            order_id=order.id,
            portfolio_id=order.portfolio_id,
            broker_id=self.broker_id,
            instrument=order.symbol,
            order_type=order.type,
            side=order.side,
            requested_quantity=order.quantity,
            filled_quantity=order.filled_quantity,
            remaining_quantity=order.remaining_quantity,
            average_fill_price=0.0,
            last_fill_price=0.0,
            status=OrderStatus.CANCELLED,
            execution_latency_ms=latency
        )

    async def get_health(self) -> Dict:
        return {
            "status": "HEALTHY" if self.connected else "DISCONNECTED",
            "latency_ms": self.latency_sim_ms,
            "connected": self.connected,
            "timestamp": datetime.utcnow().isoformat()
        }


class BrokerRegistry:
    """
    Broker registration directory containing available broker connections.
    """
    _instance: Optional['BrokerRegistry'] = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(BrokerRegistry, cls).__new__(cls)
            cls._instance.brokers = {}
        return cls._instance

    def register_broker(self, name: str, adapter: BrokerInterface):
        self.brokers[name] = adapter

    def get_broker(self, name: str) -> Optional[BrokerInterface]:
        return self.brokers.get(name)

    def list_brokers(self) -> List[str]:
        return list(self.brokers.keys())


async def asyncio_sleep_ms(ms: int):
    import asyncio
    await asyncio.sleep(ms / 1000.0)

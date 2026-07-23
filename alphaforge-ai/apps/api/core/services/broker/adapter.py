import abc
import time
import random
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger("alphaforge-api.broker")

class BrokerConnectionError(Exception):
    pass

class BaseBrokerAdapter(abc.ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.is_connected = False

    @abc.abstractmethod
    async def connect(self) -> bool:
        pass

    @abc.abstractmethod
    async def disconnect(self) -> bool:
        pass

    @abc.abstractmethod
    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        pass

    @abc.abstractmethod
    async def cancel_order(self, order_id: str) -> bool:
        pass

    @abc.abstractmethod
    async def get_holdings(self) -> List[Dict[str, Any]]:
        pass

    @abc.abstractmethod
    async def get_positions(self) -> List[Dict[str, Any]]:
        pass

    @abc.abstractmethod
    async def get_margins(self) -> Dict[str, Any]:
        pass


class ZerodhaKiteAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Zerodha Kite API gateway...")
        await time_delay_mock(100)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("Kite is disconnected")
        await time_delay_mock(50)
        return {
            "order_id": f"KITE-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": float(order_intent["price"]) * float(order_intent["quantity"]) * 0.0003,
            "latency_ms": 50
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return [{"symbol": "RELIANCE", "quantity": 100, "average_price": 2450.0}]

    async def get_positions(self) -> List[Dict[str, Any]]:
        return [{"symbol": "INFY", "quantity": 50, "average_price": 1600.0}]

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 500000.0, "used": 120000.0}


class AngelOneAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Angel One SmartAPI...")
        await time_delay_mock(120)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("AngelOne SmartAPI is disconnected")
        await time_delay_mock(70)
        return {
            "order_id": f"ANGEL-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": 20.0,
            "latency_ms": 70
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return [{"symbol": "TCS", "quantity": 30, "average_price": 3500.0}]

    async def get_positions(self) -> List[Dict[str, Any]]:
        return []

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 450000.0, "used": 50000.0}


class UpstoxAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Upstox API...")
        await time_delay_mock(80)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("Upstox disconnected")
        await time_delay_mock(60)
        return {
            "order_id": f"UPSTOX-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": 20.0,
            "latency_ms": 60
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return []

    async def get_positions(self) -> List[Dict[str, Any]]:
        return []

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 300000.0, "used": 0.0}


class InteractiveBrokersAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Interactive Brokers Gateway...")
        await time_delay_mock(250)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("IBKR TWS/Gateway disconnected")
        await time_delay_mock(120)
        return {
            "order_id": f"IBKR-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": max(1.0, float(order_intent["quantity"]) * 0.005),
            "latency_ms": 120
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return [{"symbol": "AAPL", "quantity": 150, "average_price": 180.0}]

    async def get_positions(self) -> List[Dict[str, Any]]:
        return [{"symbol": "MSFT", "quantity": 40, "average_price": 420.0}]

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 850000.0, "used": 190000.0}


class AlpacaAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Alpaca Markets API...")
        await time_delay_mock(90)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("Alpaca connection failed")
        await time_delay_mock(80)
        return {
            "order_id": f"ALPACA-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": 0.0,
            "latency_ms": 80
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return [{"symbol": "NVDA", "quantity": 100, "average_price": 125.0}]

    async def get_positions(self) -> List[Dict[str, Any]]:
        return []

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 60000.0, "used": 12500.0}


class BinanceAdapter(BaseBrokerAdapter):
    async def connect(self) -> bool:
        logger.info("Connecting to Binance API Spot/Futures...")
        await time_delay_mock(150)
        self.is_connected = True
        return True

    async def disconnect(self) -> bool:
        self.is_connected = False
        return True

    async def submit_order(self, order_intent: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_connected:
            raise BrokerConnectionError("Binance signature validation failed")
        await time_delay_mock(95)
        return {
            "order_id": f"BINANCE-{uuid_suffix()}",
            "status": "FILLED",
            "filled_qty": order_intent["quantity"],
            "avg_price": order_intent["price"],
            "commission": float(order_intent["price"]) * float(order_intent["quantity"]) * 0.001,
            "latency_ms": 95
        }

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_holdings(self) -> List[Dict[str, Any]]:
        return [{"symbol": "BTCUSDT", "quantity": 0.5, "average_price": 64000.0}]

    async def get_positions(self) -> List[Dict[str, Any]]:
        return [{"symbol": "ETHUSDT", "quantity": 2.5, "average_price": 3400.0}]

    async def get_margins(self) -> Dict[str, Any]:
        return {"available": 125000.0, "used": 9000.0}


async def time_delay_mock(ms: int):
    # Quick non-blocking async delay simulator
    import asyncio
    await asyncio.sleep(ms / 1000.0)

def uuid_suffix() -> str:
    import uuid
    return str(uuid.uuid4())[:8].upper()

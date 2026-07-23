import time
import logging
from typing import Dict, Any, List, Optional
from core.services.broker.gateway import BrokerGateway

logger = logging.getLogger("alphaforge-api.sor")

class SmartOrderRouter:
    _instance: Optional["SmartOrderRouter"] = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(SmartOrderRouter, cls).__new__(cls, *args, **kwargs)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.gateway = BrokerGateway()
        # Keep track of simulated broker latencies
        self.broker_latencies: Dict[str, List[float]] = {
            "KITE": [45.0, 52.0, 48.0],
            "ANGELONE": [68.0, 72.0, 70.0],
            "UPSTOX": [58.0, 60.0, 62.0],
            "IBKR": [115.0, 120.0, 118.0],
            "ALPACA": [78.0, 82.0, 80.0],
            "BINANCE": [90.0, 95.0, 92.0]
        }
        self._initialized = True

    def track_latency(self, broker_id: str, latency_ms: float):
        broker_key = broker_id.upper()
        if broker_key not in self.broker_latencies:
            self.broker_latencies[broker_key] = []
        self.broker_latencies[broker_key].append(latency_ms)
        # Keep last 50 points
        if len(self.broker_latencies[broker_key]) > 50:
            self.broker_latencies[broker_key] = self.broker_latencies[broker_key][-50:]

    def get_avg_latency(self, broker_id: str) -> float:
        broker_key = broker_id.upper()
        latencies = self.broker_latencies.get(broker_key, [])
        if not latencies:
            return 100.0  # Default fallback
        return sum(latencies) / len(latencies)

    async def route_order(
        self,
        asset_id: str,
        qty: float,
        price: float,
        side: str,
        preferred_broker: str
    ) -> str:
        """
        Determines the optimal broker target. If preferred broker is down, routes to a secondary broker.
        """
        broker_key = preferred_broker.upper()
        
        # Check connection status of preferred adapter
        try:
            adapter = await self.gateway.get_adapter(broker_key)
            if adapter.is_connected:
                return broker_key
        except Exception:
            logger.warning(f"Preferred broker {broker_key} is down or unable to connect. Routing failover...")

        # Failover search: find first connected or connectable broker that matches asset types
        # Cryptos -> Binance, US stocks -> IBKR/Alpaca, Indian stocks -> Kite/AngelOne/Upstox
        is_crypto = any(word in asset_id.upper() for word in ["USDT", "BTC", "ETH", "SOL", "BNB"])
        is_us_stock = any(word in asset_id.upper() for word in ["AAPL", "MSFT", "NVDA", "AMZN", "GOOG"])

        failover_order = []
        if is_crypto:
            failover_order = ["BINANCE", "ALPACA", "IBKR"]
        elif is_us_stock:
            failover_order = ["IBKR", "ALPACA"]
        else:
            failover_order = ["KITE", "ANGELONE", "UPSTOX"]

        for broker in failover_order:
            if broker == broker_key:
                continue
            try:
                adapter = await self.gateway.get_adapter(broker)
                if adapter.is_connected:
                    logger.info(f"Routed order for {asset_id} to failover target: {broker}")
                    return broker
            except Exception:
                continue

        # If no active adapters, stick to preferred broker for error reporting
        return broker_key

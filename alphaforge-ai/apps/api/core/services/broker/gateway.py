from typing import Dict, List, Any, Optional
import logging
from core.services.broker.adapter import (
    BaseBrokerAdapter,
    ZerodhaKiteAdapter,
    AngelOneAdapter,
    UpstoxAdapter,
    InteractiveBrokersAdapter,
    AlpacaAdapter,
    BinanceAdapter
)

logger = logging.getLogger("alphaforge-api.broker.gateway")

class BrokerGateway:
    _instance: Optional["BrokerGateway"] = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(BrokerGateway, cls).__new__(cls, *args, **kwargs)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.adapters: Dict[str, BaseBrokerAdapter] = {}
        self._initialized = True

    async def get_adapter(self, broker_id: str, config: Optional[Dict[str, Any]] = None) -> BaseBrokerAdapter:
        broker_key = broker_id.upper()
        if broker_key in self.adapters:
            return self.adapters[broker_key]

        cfg = config or {}
        adapter: BaseBrokerAdapter

        if broker_key == "KITE":
            adapter = ZerodhaKiteAdapter(cfg)
        elif broker_key == "ANGELONE":
            adapter = AngelOneAdapter(cfg)
        elif broker_key == "UPSTOX":
            adapter = UpstoxAdapter(cfg)
        elif broker_key == "IBKR":
            adapter = InteractiveBrokersAdapter(cfg)
        elif broker_key == "ALPACA":
            adapter = AlpacaAdapter(cfg)
        elif broker_key == "BINANCE":
            adapter = BinanceAdapter(cfg)
        else:
            # Extensible fallback: default to Alpaca generic simulation
            logger.warning(f"Unknown broker_id {broker_id}, defaulting to generic Alpaca simulation adapter.")
            adapter = AlpacaAdapter(cfg)

        await adapter.connect()
        self.adapters[broker_key] = adapter
        return adapter

    async def disconnect_all(self):
        for broker_key, adapter in list(self.adapters.items()):
            try:
                await adapter.disconnect()
            except Exception as e:
                logger.error(f"Disconnect failed for {broker_key}: {e}")
        self.adapters.clear()

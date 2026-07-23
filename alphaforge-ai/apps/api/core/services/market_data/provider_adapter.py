import asyncio
import random
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import List, Dict, Callable, Any

logger = logging.getLogger(__name__)

class BaseProvider(ABC):
    """
    Abstract interface for all Market Data Providers.
    Decoupled design ensures adapters can be swapped or tested in isolation.
    """
    def __init__(self, name: str):
        self.name = name
        self.on_tick_callback: Optional[Callable[[Dict[str, Any]], None]] = None
        self.on_status_callback: Optional[Callable[[str, bool], None]] = None
        self.is_connected = False
        self.subscribed_symbols: set = set()

    def register_callbacks(self, on_tick: Callable[[Dict[str, Any]], None], on_status: Callable[[str, bool], None]):
        self.on_tick_callback = on_tick
        self.on_status_callback = on_status

    @abstractmethod
    async def connect(self) -> bool:
        pass

    @abstractmethod
    async def disconnect(self) -> bool:
        pass

    @abstractmethod
    async def subscribe(self, symbols: List[str]):
        pass

    @abstractmethod
    async def unsubscribe(self, symbols: List[str]):
        pass


class MockProvider(BaseProvider):
    """
    Mock Data Provider simulating real-time exchange ticks.
    Implements a random walk algorithm to construct high-frequency trades and quotes.
    """
    def __init__(self):
        super().__init__("MOCK_PROVIDER")
        self._streaming_task: Optional[asyncio.Task] = None
        
        # Seed initial prices for mocked universe
        self.prices: Dict[str, float] = {
            "RELIANCE": 2450.0,
            "TCS": 3400.0,
            "INFY": 1500.0,
            "NIFTY": 18500.0,
            "AAPL": 175.0,
            "MSFT": 320.0,
        }
        
        self.volumes: Dict[str, int] = {symbol: 100000 for symbol in self.prices}

    async def connect(self) -> bool:
        if self.is_connected:
            return True
        
        self.is_connected = True
        logger.info(f"{self.name} connected successfully.")
        if self.on_status_callback:
            self.on_status_callback(self.name, True)
            
        # Start background simulator loop
        self._streaming_task = asyncio.create_task(self._simulator_loop())
        return True

    async def disconnect(self) -> bool:
        if not self.is_connected:
            return True
        
        self.is_connected = False
        if self._streaming_task:
            self._streaming_task.cancel()
            try:
                await self._streaming_task
            except asyncio.CancelledError:
                pass
            self._streaming_task = None
            
        logger.info(f"{self.name} disconnected.")
        if self.on_status_callback:
            self.on_status_callback(self.name, False)
        return True

    async def subscribe(self, symbols: List[str]):
        for sym in symbols:
            self.subscribed_symbols.add(sym)
            if sym not in self.prices:
                # Dynamically seed new symbol
                self.prices[sym] = random.uniform(10.0, 1000.0)
                self.volumes[sym] = 50000
        logger.info(f"{self.name} subscribed to: {symbols}")

    async def unsubscribe(self, symbols: List[str]):
        for sym in symbols:
            if sym in self.subscribed_symbols:
                self.subscribed_symbols.remove(sym)
        logger.info(f"{self.name} unsubscribed from: {symbols}")

    async def _simulator_loop(self):
        try:
            while self.is_connected:
                if not self.subscribed_symbols:
                    await asyncio.sleep(0.5)
                    continue

                # Batch generate tick updates for a subset of subscribed symbols
                active_symbols = list(self.subscribed_symbols)
                # Randomly update 1 or more active symbols
                to_update = random.sample(active_symbols, min(len(active_symbols), random.randint(1, 3)))
                
                for sym in to_update:
                    # Random walk percentage change
                    pct_change = random.uniform(-0.0015, 0.0015)
                    self.prices[sym] = round(self.prices[sym] * (1.0 + pct_change), 2)
                    
                    # Update volume and spreads
                    tick_vol = random.randint(1, 500)
                    self.volumes[sym] += tick_vol
                    spread = round(self.prices[sym] * 0.0005, 2)
                    
                    # Build and dispatch raw tick dictionary payload
                    tick_payload = {
                        "provider": self.name,
                        "symbol": sym,
                        "exchange": "NSE" if sym in ["RELIANCE", "TCS", "INFY", "NIFTY"] else "NASDAQ",
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "last_price": self.prices[sym],
                        "volume": self.volumes[sym],
                        "bid_price": round(self.prices[sym] - spread / 2.0, 2),
                        "bid_qty": random.randint(10, 100),
                        "ask_price": round(self.prices[sym] + spread / 2.0, 2),
                        "ask_qty": random.randint(10, 100),
                    }
                    
                    if self.on_tick_callback:
                        self.on_tick_callback(tick_payload)
                        
                # Sleep dynamic interval (simulate standard ticks pacing, e.g. 50-200ms)
                await asyncio.sleep(random.uniform(0.05, 0.2))
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Simulator exception running: {str(e)}", exc_info=True)

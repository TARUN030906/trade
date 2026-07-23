import asyncio
import logging
from typing import List, Dict, Any, Optional

from core.services.market_data.provider_adapter import BaseProvider, MockProvider
from core.services.market_data.normalization import NormalizationEngine
from core.services.market_data.validation import ValidationEngine
from core.services.market_data.tick_processor import TickProcessor
from core.services.market_data.ohlc_aggregator import OHLCAggregator
from core.services.market_data.streaming_engine import StreamingEngine
from core.services.market_data.replay_engine import ReplayEngine
from core.services.market_data.health_monitor import HealthMonitor

logger = logging.getLogger(__name__)

class FeedManager:
    """
    Authoritative Orchestrator for the Market Data Platform.
    Wires: Provider -> Normalization -> Validation -> TickProcessor -> OHLCAggregator -> StreamingEngine.
    Enforces that downstream consumers ingest sanitized, normalized data.
    """
    def __init__(
        self,
        provider: Optional[BaseProvider] = None,
        streaming_engine: Optional[StreamingEngine] = None
    ):
        self.provider = provider or MockProvider()
        self.streaming_engine = streaming_engine or StreamingEngine()
        
        self.normalization_engine = NormalizationEngine()
        self.validation_engine = ValidationEngine()
        self.tick_processor = TickProcessor()
        self.ohlc_aggregator = OHLCAggregator()
        self.replay_engine = ReplayEngine()
        self.health_monitor = HealthMonitor()
        
        self.is_running = False

    async def start(self):
        """
        Initializes pipeline components and starts streaming data acquisition.
        """
        if self.is_running:
            return
            
        logger.info("Starting Market Data Pipeline...")
        self.is_running = True
        
        # Start underlying database flush and redis services
        await self.tick_processor.initialize()
        await self.ohlc_aggregator.initialize()
        await self.streaming_engine.start()
        
        # Bind provider stream callbacks to feed manager ingest system
        self.provider.register_callbacks(
            on_tick=self.on_provider_tick,
            on_status=self.on_provider_status
        )
        
        # Connect simulation feed
        await self.provider.connect()
        logger.info("Market Data Pipeline started.")

    async def stop(self):
        if not self.is_running:
            return
            
        logger.info("Stopping Market Data Pipeline...")
        self.is_running = False
        
        await self.provider.disconnect()
        await self.tick_processor.stop()
        await self.ohlc_aggregator.stop()
        await self.streaming_engine.stop()
        logger.info("Market Data Pipeline stopped.")

    def on_provider_tick(self, raw_tick: Dict[str, Any]):
        """
        Synchronous pipeline entry point triggered when provider emits tick updates.
        Dispatches async processing pipeline tasks immediately.
        """
        self.health_monitor.record_tick_receive()
        
        # Schedule asynchronous pipeline process task to handle ingestion
        asyncio.create_task(self._process_feed_tick(raw_tick))

    async def _process_feed_tick(self, raw_tick: Dict[str, Any]):
        # 1. Normalization
        normalized = self.normalization_engine.normalize(raw_tick)
        if not normalized:
            self.health_monitor.record_tick_dropped()
            return
            
        self.health_monitor.record_tick_normalized()

        # 2. Validation
        is_valid = self.validation_engine.validate(normalized)
        if not is_valid:
            self.health_monitor.record_tick_dropped()
            return

        self.health_monitor.record_tick_validated()
        self.health_monitor.record_latency(raw_tick["timestamp"])

        # 3. Parallel Processing & Aggregation
        # Dispatch to TickProcessor (db/latest cache) & OHLCAggregator concurrently
        await asyncio.gather(
            self.tick_processor.process_tick(normalized),
            self.ohlc_aggregator.process_tick(normalized),
            return_exceptions=True
        )

    def on_provider_status(self, provider_name: str, connected: bool):
        logger.info(f"Provider {provider_name} status updated: Connected = {connected}")

    # Replay binding gateway
    def start_replay_feed(
        self,
        replay_id: str,
        instrument_id: Any,
        symbol: str,
        exchange: str,
        start_time: Any,
        end_time: Any,
        speed_multiplier: float
    ):
        """
        Links historical replay emits directly into our normalization pipeline.
        Allows past ticks to register on active socket clients.
        """
        asyncio.create_task(
            self.replay_engine.start_replay(
                replay_id=replay_id,
                instrument_id=instrument_id,
                symbol=symbol,
                exchange=exchange,
                start_time=start_time,
                end_time=end_time,
                speed_multiplier=speed_multiplier,
                on_tick_emit=self.on_provider_tick
            )
        )

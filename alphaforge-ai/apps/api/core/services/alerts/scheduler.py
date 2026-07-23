import asyncio
import logging
import time
from typing import Callable, Dict, Any, List, Optional
from .manager import AlertManager, AlertOccurrence

logger = logging.getLogger(__name__)

class AlertScheduler:
    def __init__(
        self,
        manager: AlertManager,
        instruments: List[str],
        timeframes: List[str],
        context_provider: Callable[[str, str], Dict[str, Any]],
        interval_seconds: float = 5.0
    ):
        self.manager = manager
        self.instruments = instruments
        self.timeframes = timeframes
        self.context_provider = context_provider
        self.interval_seconds = interval_seconds
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._on_trigger_callbacks: List[Callable[[AlertOccurrence], None]] = []

    def register_on_trigger_callback(self, callback: Callable[[AlertOccurrence], None]) -> None:
        self._on_trigger_callbacks.append(callback)

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())
        logger.info("AlertScheduler background daemon started.")

    def stop(self) -> None:
        if not self._running:
            return
        self._running = False
        if self._task:
            self._task.cancel()
            self._task = None
        logger.info("AlertScheduler background daemon stopped.")

    async def _run_loop(self) -> None:
        while self._running:
            try:
                # Trigger alerts evaluation iteration
                self.manager.evaluate_active_alerts(
                    instruments=self.instruments,
                    timeframes=self.timeframes,
                    context_provider=self.context_provider,
                    on_trigger_callback=self._notify_callbacks
                )
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in AlertScheduler loop cycle: {e}")
            
            # Wait for next evaluation cycle
            await asyncio.sleep(self.interval_seconds)

    def _notify_callbacks(self, occurrence: AlertOccurrence) -> None:
        for cb in self._on_trigger_callbacks:
            try:
                cb(occurrence)
            except Exception as e:
                logger.error(f"Callback error in AlertScheduler trigger notifier: {e}")
                continue
pre_scheduler: Optional[AlertScheduler] = None

from typing import Dict, Any, List, Optional
import json
import logging
import pandas as pd
from redis_client import get_redis_client
from core.services.patterns.base import DetectedPattern, PatternType
from core.services.patterns.registry import pattern_registry
from core.services.patterns.plugins.candlesticks import CandlestickPatternsPlugin
from core.services.patterns.plugins.chart_patterns import ChartPatternsPlugin
from core.services.patterns.plugins.breakouts import BreakoutPatternsPlugin
from core.services.patterns.plugins.structures import MarketStructuresPlugin
from core.services.patterns.historical_tracker import historical_tracker

logger = logging.getLogger(__name__)

class PatternEngine:
    """
    Orchestrator that executes pattern detection across all active plugins,
    maintains a Redis cache of occurrences, and publishes alerts.
    """
    def __init__(self):
        self.redis = get_redis_client()
        self._initialize_plugins()

    def _initialize_plugins(self):
        # Register standard pattern engines
        pattern_registry.register_plugin(CandlestickPatternsPlugin())
        pattern_registry.register_plugin(ChartPatternsPlugin())
        pattern_registry.register_plugin(BreakoutPatternsPlugin())
        pattern_registry.register_plugin(MarketStructuresPlugin())

    def analyze(self, symbol: str, timeframe: str, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        """
        Runs all registered pattern plugins on a candle DataFrame.
        Resolves confirmations and writes updates to Redis cache.
        """
        all_detected = []
        plugins = pattern_registry.get_all_plugins()
        
        for plugin in plugins:
            try:
                patterns_found = plugin.detect(df, ta)
                all_detected.extend(patterns_found)
            except Exception as e:
                logger.error(f"Error executing pattern plugin '{plugin.name}': {e}", exc_info=True)

        # Record occurrences in historical tracker
        for pat in all_detected:
            historical_tracker.record_occurrence(pat, outcome="success")

        # Cache results in Redis
        cache_key = f"patterns:latest:{symbol.upper()}:{timeframe}"
        serialized = [pat.dict() for pat in all_detected]
        
        try:
            self.redis.set(cache_key, json.dumps(serialized))
            # Publish pattern events
            pub_channel = f"patterns:events:{symbol.upper()}"
            self.redis.publish(pub_channel, json.dumps({
                "symbol": symbol.upper(),
                "timeframe": timeframe,
                "patterns": serialized
            }))
        except Exception as e:
            logger.error(f"Error caching patterns in Redis: {e}")

        return all_detected

    def get_latest_patterns(self, symbol: str, timeframe: str) -> List[Dict[str, Any]]:
        """
        Pulls cached patterns directly from Redis.
        """
        cache_key = f"patterns:latest:{symbol.upper()}:{timeframe}"
        try:
            cached = self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.error(f"Error retrieving cached patterns: {e}")
        return []

# Global orchestrator instance
pattern_engine = PatternEngine()

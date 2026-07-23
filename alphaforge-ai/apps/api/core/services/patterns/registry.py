from typing import Dict, List, Any
from core.services.patterns.base import PatternPlugin, PatternType, DetectedPattern
import logging

logger = logging.getLogger(__name__)

class PatternRegistry:
    """
    Central registry that loads and maintains pattern plugins.
    Allows dynamic registration of proprietary or custom plugins.
    """
    def __init__(self):
        self._plugins: Dict[str, PatternPlugin] = {}

    def register_plugin(self, plugin: PatternPlugin):
        """Register a new plugin instance."""
        name = plugin.name.lower()
        if name in self._plugins:
            logger.warning(f"Plugin '{plugin.name}' is already registered and will be overwritten.")
        self._plugins[name] = plugin
        logger.info(f"Registered pattern plugin: {plugin.name} ({plugin.pattern_type.value})")

    def unregister_plugin(self, name: str):
        """Unregister a plugin."""
        name = name.lower()
        if name in self._plugins:
            del self._plugins[name]

    def get_plugin(self, name: str) -> PatternPlugin:
        """Fetch a specific plugin by name."""
        return self._plugins.get(name.lower())

    def get_all_plugins(self) -> List[PatternPlugin]:
        """Fetch all registered plugins."""
        return list(self._plugins.values())

    def get_plugins_by_type(self, pattern_type: PatternType) -> List[PatternPlugin]:
        """Get all plugins of a specific PatternType."""
        return [p for p in self._plugins.values() if p.pattern_type == pattern_type]

# Global registry instance
pattern_registry = PatternRegistry()

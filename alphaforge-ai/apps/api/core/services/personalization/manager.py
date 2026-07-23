import logging
from typing import Dict, Any, List, Optional
import json

logger = logging.getLogger(__name__)

class PreferenceManager:
    """
    Manages user personal and workspace preference settings.
    Parses display density, language, timezones, number formats.
    """
    DEFAULT_PREFERENCES = {
        "theme": "dark",
        "display_density": "COZY",  # COMPACT, COZY, COMFORTABLE
        "language": "en",
        "timezone": "UTC",
        "number_format": "COMMAS",  # COMMAS, Indian, RAW
        "date_format": "YYYY-MM-DD",
        "default_landing_page": "/dashboard",
        "sound_alerts_enabled": True
    }

    @classmethod
    def get_default_preferences(cls) -> Dict[str, Any]:
        return cls.DEFAULT_PREFERENCES.copy()

    @classmethod
    def merge_preferences(cls, current: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
        merged = cls.get_default_preferences()
        merged.update(current)
        merged.update(updates)
        return merged

class ThemeManager:
    """
    Manages styling tokens, light/dark themes, and CSS layouts.
    """
    PRESET_THEMES = ["dark", "light", "glassmorphic-dark", "oled-black", "cyberpunk"]

    @classmethod
    def get_preset_themes(cls) -> List[str]:
        return cls.PRESET_THEMES

    @classmethod
    def validate_theme(cls, theme: str) -> str:
        t = theme.lower().strip()
        if t in cls.PRESET_THEMES:
            return t
        return "dark"

class ShortcutManager:
    """
    Stores keybinding configurations and command palette quick-actions shortcuts.
    """
    DEFAULT_SHORTCUTS = [
        {"action": "global.search", "key_bind": "Ctrl+K"},
        {"action": "workspace.edit", "key_bind": "Ctrl+E"},
        {"action": "tab.next", "key_bind": "Ctrl+Right"},
        {"action": "tab.prev", "key_bind": "Ctrl+Left"},
        {"action": "order.buy", "key_bind": "F1"},
        {"action": "order.sell", "key_bind": "F2"},
        {"action": "chart.clear_drawings", "key_bind": "Alt+C"},
        {"action": "news.toggle", "key_bind": "Ctrl+N"}
    ]

    @classmethod
    def get_default_shortcuts(cls) -> List[Dict[str, Any]]:
        return cls.DEFAULT_SHORTCUTS.copy()

    @classmethod
    def merge_shortcuts(cls, current: List[Dict[str, Any]], updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        lookup = {item["action"]: item for item in current}
        for upd in updates:
            action = upd.get("action")
            key_bind = upd.get("key_bind")
            if action and key_bind:
                lookup[action] = {"action": action, "key_bind": key_bind}
        return list(lookup.values())

class WatchlistManager:
    """
    Manages watchlist creation, symbol verification, format parsing.
    Supports Personal, Workspace, and Smart Watchlists.
    """
    @classmethod
    def create_empty_watchlist(cls, name: str, is_smart: bool = False, rules: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return {
            "name": name,
            "symbols": [],
            "is_smart": is_smart,
            "smart_rules": rules or {},
            "pinned_symbols": [],
            "favorites": []
        }

    @classmethod
    def parse_watchlist_export(cls, watchlist_data: Dict[str, Any], format_type: str = "json") -> str:
        """
        Formats watchlist symbols to JSON or CSV representation.
        """
        fmt = format_type.lower()
        if fmt == "json":
            return json.dumps(watchlist_data, indent=2)
        elif fmt == "csv":
            symbols = watchlist_data.get("symbols", [])
            pinned = watchlist_data.get("pinned_symbols", [])
            lines = ["Symbol,IsPinned"]
            for s in symbols:
                lines.append(f"{s},{s in pinned}")
            return "\n".join(lines)
        return ""

    @classmethod
    def parse_watchlist_import(cls, content: str, format_type: str = "json") -> Dict[str, Any]:
        """
        Imports and validates list of tickers from uploaded text string.
        """
        fmt = format_type.lower()
        if fmt == "json":
            data = json.loads(content)
            return {
                "name": data.get("name", "Imported Watchlist"),
                "symbols": data.get("symbols", []),
                "pinned_symbols": data.get("pinned_symbols", []),
                "is_smart": data.get("is_smart", False),
                "smart_rules": data.get("smart_rules", {})
            }
        elif fmt == "csv":
            lines = content.strip().split("\n")
            symbols = []
            pinned_symbols = []
            for l in lines[1:]: # skip header
                parts = l.split(",")
                if parts:
                    sym = parts[0].strip()
                    if sym:
                        symbols.append(sym)
                        if len(parts) > 1 and parts[1].strip().lower() == "true":
                            pinned_symbols.append(sym)
            return {
                "name": "CSV Imported",
                "symbols": symbols,
                "pinned_symbols": pinned_symbols,
                "is_smart": False,
                "smart_rules": {}
            }
        else:
            raise ValueError(f"Unsupported input format: {format_type}")

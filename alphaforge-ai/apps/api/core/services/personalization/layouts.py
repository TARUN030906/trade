import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class LayoutManager:
    """
    Manages custom dashboard widget locations and multi-grid screen parameters.
    Handles split views, tabbed panes configs, and multi-monitor setup allocations.
    """

    @classmethod
    def get_default_layouts(cls) -> Dict[str, Any]:
        return {
            "version": 1,
            "dashboard": {
                "active_grid_id": "default_grid",
                "grids": {
                    "default_grid": {
                        "name": "Default Executive View",
                        "widgets": [
                            {"id": "w1", "type": "market-overview", "x": 0, "y": 0, "w": 6, "h": 4},
                            {"id": "w2", "type": "watchlist", "x": 6, "y": 0, "w": 6, "h": 4},
                            {"id": "w3", "type": "portfolio-summary", "x": 0, "y": 4, "w": 4, "h": 3}
                        ]
                    }
                }
            },
            "charts": {
                "active_layout_id": "default_chart",
                "layouts": {
                    "default_chart": {
                        "name": "Standard Single Chart Pane",
                        "active_symbol": "NIFTYSpot",
                        "timeframe": "15m",
                        "indicators": [
                            {"type": "EMA", "period": 20, "color": "#ff007f"},
                            {"type": "RSI", "period": 14, "color": "#00dbff"}
                        ],
                        "drawings": [],
                        "crosshair_settings": {"visible": True, "type": "dash"},
                        "theme": "dark"
                    }
                }
            },
            "multi_monitor": {
                "monitors_count": 1,
                "mappings": []
            }
        }

    @classmethod
    def validate_and_parse_dashboard_layout(cls, layout_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses and extracts layout positioning metrics.
        """
        if not isinstance(layout_data, dict):
            return cls.get_default_layouts()["dashboard"]
        
        # Verify structure
        grids = layout_data.get("grids", {})
        parsed_grids = {}
        for g_id, g_val in grids.items():
            if not isinstance(g_val, dict):
                continue
            widgets = g_val.get("widgets", [])
            valid_widgets = []
            for w in widgets:
                if isinstance(w, dict) and "id" in w and "type" in w:
                    valid_widgets.append({
                        "id": str(w["id"]),
                        "type": str(w["type"]),
                        "x": int(w.get("x", 0)),
                        "y": int(w.get("y", 0)),
                        "w": int(w.get("w", 4)),
                        "h": int(w.get("h", 3)),
                        "collapsed": bool(w.get("collapsed", False))
                    })
            parsed_grids[g_id] = {
                "name": str(g_val.get("name", "Dashboard Grid")),
                "widgets": valid_widgets
            }
            
        return {
            "active_grid_id": str(layout_data.get("active_grid_id", "default_grid")),
            "grids": parsed_grids
        }

    @classmethod
    def validate_and_parse_chart_layout(cls, chart_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses indicators, drawings vectors and timeframe selections.
        """
        if not isinstance(chart_data, dict):
            return cls.get_default_layouts()["charts"]
            
        layouts = chart_data.get("layouts", {})
        parsed_layouts = {}
        for l_id, l_val in layouts.items():
            if not isinstance(l_val, dict):
                continue
            
            # Extract list of drawings and decorators
            drawings = l_val.get("drawings", [])
            indicators = l_val.get("indicators", [])
            
            parsed_layouts[l_id] = {
                "name": str(l_val.get("name", "Chart Layout")),
                "active_symbol": str(l_val.get("active_symbol", "NIFTYSpot")),
                "timeframe": str(l_val.get("timeframe", "15m")),
                "indicators": indicators if isinstance(indicators, list) else [],
                "drawings": drawings if isinstance(drawings, list) else [],
                "crosshair_settings": l_val.get("crosshair_settings", {"visible": True, "type": "dash"}),
                "theme": str(l_val.get("theme", "dark"))
            }
            
        return {
            "active_layout_id": str(chart_data.get("active_layout_id", "default_chart")),
            "layouts": parsed_layouts
        }

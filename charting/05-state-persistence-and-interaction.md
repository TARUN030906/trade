# Chart Workspace — State Persistence & Interaction

> State serialization schemas, keyboard shortcuts, custom workspaces, and accessibility compliance.

---

## 1. Workspace State Serialization Schema

To support workspace backups, user custom templates, and autosaves, the entire workspace state (layouts, grids, tab configurations, drawing shapes, active indicator metrics) is serialized into a single, compact JSON document.

```json
{
  "workspace_id": "ws_usr_9f8e_2d1a",
  "theme": "glassmorphism_dark",
  "active_tab_id": "tab_market_analysis",
  "tabs": [
    {
      "id": "tab_market_analysis",
      "title": "NIFTY Multi-Timeframe",
      "layout_configuration": {
        "type": "2-split-vertical",
        "charts": [
          {
            "chart_id": "ch_segment_01",
            "symbol": "NIFTY",
            "timeframe": "5m",
            "chart_type": "candlestick",
            "sync": { "crosshair": true, "zoom": true, "symbol": true },
            "indicators": [
              {
                "id": "ema_20",
                "plugin_id": "ema",
                "parameters": { "period": 20 },
                "style": { "color": "#00ffcc", "width": 1.5 }
              },
              {
                "id": "rsi_14",
                "plugin_id": "rsi",
                "parameters": { "period": 14 },
                "style": { "color": "#ff00d4", "width": 1 }
              }
            ],
            "drawings": [
              {
                "id": "dr_line_103",
                "type": "trendline",
                "points": [
                  { "time": 1721298600, "price": 19830.50 },
                  { "time": 1721302200, "price": 19890.30 }
                ],
                "properties": {
                  "color": "#ffff00",
                  "width": 1,
                  "style": "solid",
                  "locked": false,
                  "visible": true
                }
              }
            ],
            "overlays_active": {
              "ai_sr_zones": true,
              "liquidity_pools": false,
              "trading_orders": true
            }
          },
          {
            "chart_id": "ch_segment_02",
            "symbol": "NIFTY",
            "timeframe": "1h",
            "chart_type": "heikin_ashi",
            "sync": { "crosshair": true, "zoom": true, "symbol": true },
            "indicators": [],
            "drawings": [],
            "overlays_active": {
              "ai_sr_zones": true,
              "liquidity_pools": true,
              "trading_orders": false
            }
          }
        ]
      }
    }
  ],
  "watchlists": [
    {
      "id": "wl_index_options",
      "name": "Index Options",
      "symbols": ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY"]
    }
  ]
}
```

- **Autosave Engine**: Triggers an asynchronous write to Redis DB 7 (`cache:workspace:{user_id}`) every 30 seconds when changes occur, preventing loss if the browser tab crashes.
- **Local Storage Backup**: A secondary fallback saves state to browser `localStorage` under key `trademind_active_workspace` for instant page recovery.

---

## 2. Keyboard Shortcuts Dictionary

For professional traders, mouse-clicks are slow. The workspace supports context-aware key binds:

| Category | Shortcut (Windows) | Function | Action Interface |
|---|---|---|---|
| **Layout** | `Alt + 1` to `Alt + 8` | Switch grid layouts | `LayoutManager.setGridType(n)` |
| **Drawing** | `T` | Select Trendline tool | `DrawingManager.setTool('trendline')` |
| **Drawing** | `F` | Select Fibonacci Retracement | `DrawingManager.setTool('fib')` |
| **Drawing** | `Cmd/Ctrl + Z` | Undo last drawing action | `HistoryManager.undo()` |
| **Drawing** | `Cmd/Ctrl + Y` | Redo drawing action | `HistoryManager.redo()` |
| **Drawing** | `Delete` / `Backspace` | Delete selected vector | `DrawingManager.deleteActive()` |
| **Drawing** | `Esc` | Cancel active drawing / Select tool| `DrawingManager.setTool('select')` |
| **Navigation** | `Spacebar` | Cycle watchlist symbols | `WatchlistManager.next()` |
| **Navigation** | `/` | Open Symbol Search dialog | `SearchDialog.open()` |
| **Execution** | `Shift + B` | Open Buy order ticket panel | `OrderTicket.open('BUY')` |
| **Execution** | `Shift + S` | Open Sell order ticket panel | `OrderTicket.open('SELL')` |

---

## 3. Accessibility Compliance (A11Y)

The charting application implement keyboard focus traps, screen reader cues, and support contrast variables:

- **ARIA Role Mapping**: Chart canvases include `role="application"` with `aria-label="Real-time financial chart for symbol [NIFTY]"`.
- **Keyboard Navigation Tab Checks**: Screen focus moves logically from the Top Toolbar $\rightarrow$ Left Drawing Elements $\rightarrow$ Chart Workspace $\rightarrow$ Watchlist Console. Focus outlines do not interfere with indicator lines.
- **Colorblind Palettes**: Design custom color-palette configurations (e.g. Deuteranopia / Protanopia settings) that change standard green/red candles to blue/orange to assist color-deficient traders.
- **High-contrast text**: Legend labels and overlays must have a contrast ratio of at least `4.5:1` against the dark workspace grid background.

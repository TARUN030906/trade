# Charting Workspace — Layout & Component Hierarchy

> Flagship institutional-grade desktop charting workspace. Decoupled, resizable, and dynamically configurable.

---

## 1. Workspace Layout Architecture

The workspace is designed as a desktop-first, fully-customizable grid. It employs a responsive CSS Grid system combined with a JavaScript Docking Manager (e.g., GoldenLayout API) supporting resizable splitters, collapsible panels, and floating pop-out multi-window screens.

```
┌───────────────────────────────────────────────────────────────────────────────────┐
│ [TOP TOOLBAR] Symbol, Timeframe, Chart Type, Indicators, Overlays, Save/Load, Sync │
├───────────┬─────────────────────────────────────────────────┬─────────────────────┤
│ [LEFT]    │ [CENTER CHART GRID]                             │ [RIGHT PANEL]       │
│ Drawing   │                                                 │                     │
│ Toolbar   │  ┌───────────────────────┐┌───────────────────┐ │  ┌────────────────┐ │
│           │  │ Chart Area 1          ││ Chart Area 2      │ │  │ AI Signals     │ │
│ - Select  │  │ (e.g. NIFTY, 5m,      ││ (e.g. NIFTY, 1h,   │ │  │ - Target/Exit  │ │
│ - Trend   │  │  Candlestick)         ││  Heikin Ashi)     │ │  │ - Confidence   │ │
│ - Fib     │  │                       ││                   │ │  ├────────────────┤ │
│ - Fork    │  │                       ││                   │ │  │ Sentiment      │ │
│ - R:R Tool│  │                       ││                   │ │  │ - News Feed    │ │
│ - Text    │  └───────────────────────┘└───────────────────┘ │  │ - Impact Score │ │
│ - Lock    │                                                 │  ├────────────────┤ │
│ - Clear   │  ┌───────────────────────┐┌───────────────────┐ │  │ Liquidity Zones│ │
│           │  │ Chart Area 3          ││ Chart Area 4      │ │  └────────────────┘ │
│           │  │ (e.g. BANKNIFTY, 15m, ││ (e.g. FINNIFTY, 1D│ │  [Collapsible]      │
│           │  │  Renko)               ││  OHLC)            │ │                     │
│           │  │                       ││                   │ │                     │
│           │  └───────────────────────┘└───────────────────┘ │                     │
├───────────┴─────────────────────────────────────────────────┴─────────────────────┤
│ [BOTTOM TABS & CONSOLE] Watchlists | Positions | Portfolios | Orders | Logs       │
├───────────────────────────────────────────────────────────────────────────────────┤
│ [STATUS BAR] Engine Connection: Connected | Latency: 4ms | Cursor: Price/Time     │
└───────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Hierarchy

```
WorkspaceRoot (React Context for Global Global State)
├── KeyboardShortcutManager (Global key hook listener)
├── DockingLayoutContainer (GoldenLayout Wrapper)
│   ├── TopToolbar (Symbol switcher, resolution selector, indicator dropdown)
│   ├── LeftDrawingToolbar (Active drawing tool state selector)
│   ├── MainChartGrid (Handles 1 to 8 sub-chart segments)
│   │   └── ChartWindow (Encapsulates a single Charting Component instance)
│   │       ├── ChartRenderer (TradingView Lightweight Charts engine)
│   │       ├── IndicatorLayer (Renders calculated technical overlay paths)
│   │       ├── TechnicalOverlayManager (Manages lines, shapes, Fibonacci arrays)
│   │       ├── PatternOverlayLayer (Draws flags, double tops, candlestick circles)
│   │       ├── AIOverlayLayer (Draws Support/Resistance bands, Liquidity zones)
│   │       └── TradeOverlayLayer (Positions, entry/exits, drag-and-drop orders)
│   ├── RightAnalyticsPanel (Collapsible)
│   │   ├── AISignalList (Model confidence ratings, direction forecasts)
│   │   ├── NewsImpactFeed (News sentiment, macro events)
│   │   └── SetupBacktestStats (Details on similar historical setups)
│   └── BottomDockConsole
│       ├── WatchlistManager (Watchlist CRUD, multi-lists)
│       ├── PositionMonitor (Net positions, Real-Time P&L, contract sizes)
│       └── OrderTicketManager (Execution status, logs)
└── SystemStatusBar (Latency meters, WS connection lights, data feed alerts)
```

---

## 3. Dynamic Dockable Grid Allocation

The grid scales dynamically up to 8 layouts via layout templates:

| Options | Layout Type | Sync Controls |
|---|---|---|
| **Single** | $1 \times 1$ Fullscreen | None (Single Focus) |
| **2-Split** | $1 \times 2$ (Horizontal / Vertical) | Crosshair, Zoom, Symbol (Optional) |
| **4-Grid** | $2 \times 2$ Quad Grid | Crosshair, Zoom, Timeframe (Optional) |
| **6-Grid** | $2 \times 3$ Matrix Grid | Crosshair, Zoom |
| **8-Grid** | $2 \times 4$ Matrix Grid | Crosshair, Zoom |

### Linking Modes
- **Symbol Link**: When activated, changing the symbol on Chart A automatically propagates changes to all linked charts in the grid.
- **Timeframe Link**: Synchronizes bar resolutions (e.g. changing Chart A to 15m sets all linked instances to 15m).
- **Crosshair Sync**: Projects a virtual cursor coordinate line $(time, price)$ from the active chart window onto other charts targeting the same symbol or timeline segment.
- **Zoom/Scroll Sync**: Dragging or scaling structural charts shifts time boundaries on linked sheets concurrently.

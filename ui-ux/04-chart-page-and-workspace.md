# TradeMind AI — Chart Page & Charting Workspace

> The chart page is the centerpiece of TradeMind AI. It must feel faster, more professional, and more capable than TradingView.

---

## 1. Live Charts (`/charts/[symbol]`)

### Full Layout Wireframe

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Chart Toolbar                                                          │
│  ┌──────┬─────────────┬──────────┬──────────┬─────┬─────┬─────┬──────┐ │
│  │AAPL ▾│ 1m 5m 15m 1h│ 4h 1D 1W │Candle ▾  │Indic│Draw │Replay│ ⛶  │ │
│  └──────┴─────────────┴──────────┴──────────┴─────┴─────┴─────┴──────┘ │
├──────┬───────────────────────────────────────────────────────────────────┤
│      │  ┌──────────────────────────────────────────────────────────────┐ │
│ Draw │  │                                                              │ │
│ Tool │  │           Main Candlestick Chart Area                        │ │
│ bar  │  │                                                              │ │
│      │  │    ╔═══════════════════════════╗                              │ │
│  ──  │  │    ║  Crosshair OHLCV Tooltip  ║                              │ │
│  ╱   │  │    ╚═══════════════════════════╝                              │ │
│  □   │  │                                                              │ │
│  ◇   │  │     ▓▓  ▓▓      ░░  ▓▓▓▓  ░░░░                             │ │
│  ○   │  │   ▓▓▓▓▓▓▓▓  ░░░░░░  ▓▓▓▓▓▓░░░░░░░░                        │ │
│  ∿   │  │ ▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░▓▓▓▓▓▓▓▓░░░░░░░░░░                   │ │
│  T   │  │                                                              │ │
│  📏  │  │  ── SMA 20 ── SMA 50 ── SMA 200                            │ │
│      │  │  ░░ Bollinger Bands ░░                                       │ │
│      │  │  🔺 AI Signal Marker   🔶 Pattern Overlay                   │ │
│      │  │  ▲ Buy Trade Marker    ▼ Sell Trade Marker                  │ │
│      │  │                                                    Price │   │ │
│      │  │                                                    Scale │   │ │
│      │  ├──────────────────────────────────────────────────────────────┤ │
│      │  │  Volume Bars (synced)                                        │ │
│      │  │  ▓▓ ▓▓ ░░ ░░ ▓▓ ▓▓ ░░ ▓▓ ▓▓ ░░ ░░ ▓▓ ▓▓ ░░ ▓▓            │ │
│      │  ├──────────────────────────────────────────────────────────────┤ │
│      │  │  RSI (14)                                                    │ │
│      │  │  ────── 70 ─────────── overbought ──────                    │ │
│      │  │        ╱  ╲     ╱╲                                          │ │
│      │  │  ─────╱────╲───╱──╲──── 30 ─── oversold ──────             │ │
│      │  ├──────────────────────────────────────────────────────────────┤ │
│      │  │  MACD                                                        │ │
│      │  │  ── MACD ── Signal ── Histogram ▓▓▓░░░▓▓▓                   │ │
│      │  └──────────────────────────────────────────────────────────────┘ │
│      │  ┌──────────────────────────────────────────────────────────────┐ │
│      │  │ Time Axis                                   Scroll/Zoom Nav │ │
│      │  └──────────────────────────────────────────────────────────────┘ │
├──────┴───────────────────────────────────────────────────────────────────┤
│  Bottom Panel (tabs, resizable height)                                   │
│  ┌──────┬──────────┬──────────┬──────────┬──────────┬──────────────────┐ │
│  │Orders│Positions │ Trades   │ AI Panel │ Alerts   │ Symbol Info      │ │
│  ├──────┴──────────┴──────────┴──────────┴──────────┴──────────────────┤ │
│  │  Order table / Position table / Trade table (contextual)            │ │
│  │  ┌────────────────────────────────────────────────────────────────┐ │ │
│  │  │  AAPL  BUY  100  Market  Filled  ₹175.42  14:32:10           │ │ │
│  │  │  TSLA  SELL  50  Limit   Pending ₹245.00  —                  │ │ │
│  │  └────────────────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────────────── │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Chart Toolbar — Component Tree

```
ChartToolbar
├── SymbolSelector
│   ├── CurrentSymbol (AAPL) + Exchange badge (NASDAQ)
│   └── onClick → CommandPalette (filtered to symbols only)
│
├── TimeframeSelector (horizontal pill group)
│   ├── 1m │ 5m │ 15m │ 30m │ 1h │ 4h │ 1D │ 1W │ 1M
│   └── Active pill: filled accent-blue bg
│
├── ChartTypeSelector (dropdown)
│   ├── Candlestick (default)
│   ├── OHLC Bars
│   ├── Line
│   ├── Area
│   ├── Heikin-Ashi
│   ├── Renko
│   └── Tick Chart
│
├── IndicatorButton → IndicatorPanel (slide-in sheet)
├── CompareButton → Add comparison symbol overlay
├── ReplayButton → Enter replay mode (historical playback)
│
├── ChartOverlayToggles
│   ├── PatternOverlayToggle — Show/hide detected patterns
│   ├── AIOverlayToggle — Show/hide AI signal markers
│   ├── TradeOverlayToggle — Show/hide trade entry/exit markers
│   └── RiskOverlayToggle — Show/hide stop-loss / take-profit levels
│
├── LayoutSelector (grid icon → dropdown)
│   ├── 1×1 (single chart)
│   ├── 1×2 (side by side)
│   ├── 2×1 (stacked)
│   ├── 2×2 (quad)
│   ├── 1×3 (triple)
│   └── Custom...
│
└── FullscreenToggle (⛶ icon)
```

---

## 3. Drawing Toolbar — Component Tree

```
DrawingToolbar (vertical, left of chart)
├── Cursor (default selection mode)
├── Crosshair (precision crosshair)
├── ── Separator ──
├── TrendLine
├── HorizontalLine (support/resistance)
├── VerticalLine
├── RayLine
├── ExtendedLine
├── ── Separator ──
├── FibonacciRetracement
├── FibonacciExtension
├── FibonacciFan
├── ── Separator ──
├── Rectangle
├── Circle / Ellipse
├── Triangle
├── ── Separator ──
├── PriceRange (measure tool)
├── DateRange
├── ── Separator ──
├── TextAnnotation
├── Callout
├── ArrowMarker
├── ── Separator ──
├── Eraser (delete drawing)
├── ClearAll
└── DrawingPropertiesPanel (color, width, style, when drawing selected)
```

---

## 4. Indicator Manager Panel

```
IndicatorPanel (right sheet, 360px width)
├── SearchInput ("Search indicators...")
├── CategoryTabs
│   ├── Popular
│   ├── Trend
│   ├── Momentum
│   ├── Volume
│   ├── Volatility
│   └── Custom
│
├── IndicatorList
│   └── IndicatorItem (×n)
│       ├── IndicatorName ("RSI — Relative Strength Index")
│       ├── Description (1-line)
│       ├── AddButton (+)
│       └── Active state (checkmark if applied)
│
├── ActiveIndicators (bottom section)
│   └── ActiveIndicatorRow (×n)
│       ├── Name + Settings icon
│       ├── VisibilityToggle (eye icon)
│       └── RemoveButton (×)
│
└── IndicatorSettingsModal (on settings click)
    ├── ParameterInputs (Period, Source, etc.)
    ├── StyleSettings (Color, Width, Line style)
    └── Apply / Reset / Cancel
```

### Supported Indicators (50+)

| Category | Indicators |
|---|---|
| **Trend** | SMA, EMA, WMA, DEMA, TEMA, VWAP, Ichimoku, Parabolic SAR, Supertrend, ADX |
| **Momentum** | RSI, MACD, Stochastic, CCI, Williams %R, ROC, MFI, TSI, Ultimate Oscillator |
| **Volatility** | Bollinger Bands, ATR, Keltner Channels, Donchian Channels, Standard Deviation |
| **Volume** | Volume, OBV, VWAP, Volume Profile, Accumulation/Distribution, CMF, Force Index |
| **Custom** | User-defined formula indicators |

---

## 5. Multi-Chart Workspace (`/charts`)

### Tab System

```
ChartTabBar
├── ChartTab (×n, closeable, draggable)
│   ├── SymbolLabel ("AAPL 1D")
│   ├── CloseButton (×)
│   └── ActiveIndicator (bottom accent-blue bar)
├── NewTabButton (+)
└── LayoutSelector → ChartLayoutGrid
```

### Layout Grid Options

```
1×1                 1×2                 2×1
┌───────────┐    ┌─────┬─────┐    ┌───────────┐
│           │    │     │     │    │           │
│   Chart   │    │  A  │  B  │    │     A     │
│           │    │     │     │    │           │
└───────────┘    └─────┴─────┘    ├───────────┤
                                   │     B     │
2×2                 1×3            └───────────┘
┌─────┬─────┐    ┌───┬───┬───┐
│  A  │  B  │    │   │   │   │
│     │     │    │ A │ B │ C │
├─────┼─────┤    │   │   │   │
│  C  │  D  │    └───┴───┴───┘
│     │     │
└─────┴─────┘
```

Each chart panel is independent: own symbol, timeframe, indicators, chart type.
Crosshair synced across panels on same symbol.

---

## 6. Chart Overlays

### 6.1 AI Signal Overlay

```
On chart:
  🔺 Green triangle at entry point + dotted line to target
  🔻 Red triangle at stop-loss level
  Tooltip on hover: "AI BUY Signal · Confidence: 78% · Target: ₹182 · Stop: ₹170"
```

### 6.2 Pattern Overlay

```
On chart:
  Dashed outline highlighting detected pattern shape
  Label: "Head & Shoulders · Confidence: 82%"
  Tooltip: Pattern description + historical win rate
```

### 6.3 Trade Overlay

```
On chart:
  ▲ Green arrow at BUY entry point
  ▼ Red arrow at SELL exit point
  Connecting line with P&L label
  Active positions: horizontal dashed line at entry price
```

### 6.4 Risk Overlay

```
On chart:
  Green dashed line: Take-profit level
  Red dashed line: Stop-loss level
  Shaded zone: Risk area (red tint below stop, green tint above target)
  Position risk label: "Risk: 2.1% of portfolio"
```

---

## 7. Technical Indicators Panel (`/indicators`)

Dedicated full-page indicator analysis view:

```
IndicatorsPage
├── SymbolSelector + TimeframeSelector
├── IndicatorGrid (4-column responsive grid)
│   └── IndicatorCard (×n)
│       ├── IndicatorName + Current Value
│       ├── SignalBadge ("Buy" / "Sell" / "Neutral")
│       ├── MiniChart (indicator line, 50-bar)
│       └── Key levels (overbought/oversold markers)
│
├── IndicatorSummary
│   ├── OverallSignal ("Strong Buy" / 12 Buy, 3 Sell, 5 Neutral)
│   └── SignalBar (horizontal stacked bar: green|amber|red)
│
└── ConfluenceMatrix
    └── Table: Indicator × Timeframe → signal direction
```

---

## 8. Pattern Scanner (`/patterns`)

```
PatternScannerPage
├── ScannerToolbar
│   ├── PatternTypeFilter (multi-select: H&S, Double Top, Triangle, etc.)
│   ├── ConfidenceSlider (min 50% → 100%)
│   ├── TimeframeFilter
│   └── ScanButton → triggers scan
│
├── ResultsTable (DataTable)
│   └── PatternRow
│       ├── SymbolCell
│       ├── PatternType + icon
│       ├── ConfidenceBar
│       ├── Timeframe badge
│       ├── DetectedAt timestamp
│       ├── MiniChart (with pattern highlighted)
│       └── ViewChartButton → opens in chart page
│
└── PatternDetailSheet (on row click)
    ├── FullChart with PatternOverlay
    ├── PatternDescription
    ├── HistoricalWinRate
    ├── ExpectedMove range
    └── AIAnalysis text block
```

---

## 9. Volume Profile (`/volume-profile`)

```
VolumeProfilePage
├── SymbolSelector + DateRange
├── MainChart (candlestick with horizontal volume profile overlay)
│   ├── CandlestickChart
│   ├── VolumeProfileBars (horizontal bars at price levels)
│   │   ├── HighVolumeNode (highlighted)
│   │   ├── LowVolumeNode
│   │   └── PointOfControl (POC — red line)
│   └── ValueArea (70% shaded zone)
│
├── VolumeStats
│   ├── POC Price
│   ├── Value Area High
│   ├── Value Area Low
│   ├── Total Volume
│   └── Session comparison table
│
└── AIInsight
    └── "Volume concentrated at ₹175 level — strong support zone"
```

---

## 10. Chart Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Cmd+K` / `Ctrl+K` | Symbol search |
| `Space` | Toggle crosshair |
| `F` | Fullscreen chart |
| `R` | Replay mode |
| `1–9` | Timeframe quick switch |
| `Alt+I` | Open indicator panel |
| `Alt+D` | Toggle drawing mode |
| `Escape` | Cancel current drawing / close panel |
| `Ctrl+Z` | Undo last drawing |
| `Delete` | Delete selected drawing |
| `+` / `-` | Zoom in / out |
| `←` / `→` | Pan left / right |
| `Home` | Reset to latest data |

# TradeMind AI — Navigation, Layout & Component Library

---

## 1. Global Layout Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│  Top Navigation Bar (48px)                                          │
│  ┌─────┬──────────────────────────┬──────────────────────────────┐  │
│  │ Logo│  Symbol Search / Cmd-K   │  Notif │ Theme │ User Avatar │  │
│  └─────┴──────────────────────────┴──────────────────────────────┘  │
├────────┬─────────────────────────────────────────────────────────────┤
│        │                                                             │
│  Left  │  Main Workspace Area                                       │
│  Side  │  ┌──────────────────────────────────────────────────────┐  │
│  bar   │  │  Tab Bar (page tabs, closeable)                      │  │
│  64px  │  ├──────────────────────────────────────────────────────┤  │
│  or    │  │                                                      │  │
│  240px │  │  Content Panels (resizable, dockable)                │  │
│        │  │                                                      │  │
│        │  │  ┌──────────────┬──────────────────────────────┐     │  │
│        │  │  │  Panel A     │  Panel B                     │     │  │
│        │  │  │  (watchlist) │  (chart)                     │     │  │
│        │  │  │              │                              │     │  │
│        │  │  ├──────────────┴──────────────────────────────┤     │  │
│        │  │  │  Panel C (orders / positions / trades)      │     │  │
│        │  │  └────────────────────────────────────────────-┘     │  │
│        │  └──────────────────────────────────────────────────────┘  │
├────────┴─────────────────────────────────────────────────────────────┤
│  Status Bar (28px) — Connection · Latency · Market Status · Account │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 2. Top Navigation Bar

### Component Tree

```
TopNavBar
├── LogoMark                    — TradeMind AI icon (24px)
├── SymbolSearch                — Click → Command Palette (Cmd+K)
│   └── SearchInput             — Floating search with autocomplete
├── MarketStatusIndicator       — "Market Open" green dot / "Closed" gray
├── NavActions
│   ├── ConnectionIndicator     — Green/Amber/Red dot + latency (ms)
│   ├── NotificationBell        — Icon + unread badge count
│   │   └── NotificationDropdown
│   │       ├── NotificationItem (repeated)
│   │       └── "View All" link
│   ├── ThemeToggle             — Moon / Sun icon
│   └── UserAvatar              — Initials circle + dropdown
│       └── UserDropdown
│           ├── Profile link
│           ├── Settings link
│           ├── Subscription link
│           ├── Keyboard Shortcuts
│           └── Logout
└── └── PaperTradingBadge      — "PAPER" amber pill when paper trading active
```

---

## 3. Left Sidebar

### Collapsed Mode (64px)

Icon-only vertical navigation with tooltips on hover.

### Expanded Mode (240px)

Icon + label + optional badge count.

### Navigation Items

```
Sidebar
├── [icon] Dashboard               → /dashboard
├── ── Market ──────────
├── [icon] Market Watch            → /market
├── [icon] Watchlists              → /watchlists
├── [icon] Live Charts             → /charts
├── [icon] Screener               → /screener
├── ── AI & Analysis ──────────
├── [icon] AI Analysis             → /ai
├── [icon] AI Chat                 → /ai/chat
├── [icon] Pattern Scanner         → /patterns
├── [icon] News                    → /news
├── [icon] Economic Calendar       → /calendar
├── ── Options ──────────
├── [icon] Option Chain            → /options
├── [icon] Greeks                  → /options/greeks
├── [icon] OI Analysis             → /options/oi
├── ── Market Intel ──────────
├── [icon] Heatmap                 → /heatmap
├── [icon] Volume Profile          → /volume-profile
├── [icon] Sector Analysis         → /sectors
├── [icon] Global Markets          → /global
├── ── Trading ──────────
├── [icon] Paper Trading           → /trading
├── [icon] Orders                  → /trading/orders
├── [icon] Trade History           → /trading/history
├── [icon] Virtual Portfolio       → /portfolio
├── ── Strategy ──────────
├── [icon] Backtesting             → /backtest
├── [icon] Strategy Builder        → /strategy
├── ── Analytics ──────────
├── [icon] Performance             → /analytics/performance
├── [icon] Risk Dashboard          → /analytics/risk
├── [icon] AI Models               → /ai/models
├── ── System ──────────
├── [icon] Settings                → /settings
├── [icon] Logs                    → /logs
├── [icon] Admin                   → /admin  (admin role only)
└── SidebarCollapseToggle          — ‹/› chevron at bottom
```

---

## 4. Command Palette (Cmd+K)

```
CommandPalette (modal overlay)
├── SearchInput                     — "Search symbols, pages, actions…"
├── RecentSearches                  — Last 5 searches
├── ResultGroups
│   ├── Symbols                     — AAPL, MSFT, TSLA (show price)
│   ├── Pages                       — Dashboard, Charts, Settings...
│   ├── Actions                     — "Place Order", "New Watchlist"
│   └── Indicators                  — "Add RSI", "Add MACD"
└── KeyboardHints                   — ↑↓ Navigate · Enter Select · Esc Close
```

---

## 5. Status Bar (Bottom)

```
StatusBar (28px)
├── ConnectionStatus       — "Connected" green / "Reconnecting…" amber
├── Latency                — "12ms" mono font
├── MarketStatus           — "NSE Open" / "NYSE Closed (Pre-Market)"
├── DataFreshness          — "Last update: 2s ago"
├── Separator
├── PaperAccountSummary    — "Paper: ₹10,00,000 · P&L: +₹12,345 (+1.23%)"
└── VersionTag             — "v1.0.0-beta"
```

---

## 6. Reusable Component Library

### 6.1 Data Components

| Component | Description |
|---|---|
| `PriceDisplay` | Mono-font price with color-coded change (green/red) + flash animation on tick |
| `ChangeIndicator` | Arrow ↑/↓ + percentage + absolute change, color-coded |
| `Ticker` | Mini symbol card: logo + symbol + price + change (used in watchlist, search) |
| `DataTable` | Sortable, filterable, virtualized table with fixed header and row hover |
| `SparklineChart` | Tiny inline chart (40×20px) showing 24h price movement |
| `MiniChart` | Small chart (200×100px) for cards and summaries |
| `StatCard` | Label + large value + change indicator + optional sparkline |
| `MetricRow` | Label–value row for details panels (proportionally spaced) |

### 6.2 Form Components

| Component | Description |
|---|---|
| `Input` | Shadcn input with dark theme, focus ring, optional prefix/suffix icons |
| `Select` | Shadcn select dropdown, dark themed, searchable for long lists |
| `Switch` | Animated toggle switch (spring-snappy) |
| `Slider` | Range slider with numeric input sync (for quantity, risk limits) |
| `DatePicker` | Calendar picker with preset ranges (1D, 1W, 1M, 3M, 1Y, YTD, Custom) |
| `SearchInput` | Input with search icon, debounced onChange, clear button |
| `NumberInput` | Stepper input for quantities/prices, validated, mono font |

### 6.3 Layout Components

| Component | Description |
|---|---|
| `AppShell` | Global layout wrapper: TopNav + Sidebar + Content + StatusBar |
| `ResizablePanel` | Panel with drag handles, min/max constraints, stored sizes |
| `PanelGroup` | `react-resizable-panels` wrapper for split layouts |
| `TabBar` | Horizontal tab row with closeable tabs, drag-to-reorder |
| `Section` | Content section with optional title, description, collapse |
| `Card` | Glass-panel card with optional header, footer, padding variants |
| `Modal` | Shadcn dialog with glass backdrop, scale+fade animation |
| `Sheet` | Slide-in side panel (right/bottom), used for detail views |
| `Drawer` | Mobile-friendly bottom sheet (for responsive fallback) |

### 6.4 Feedback Components

| Component | Description |
|---|---|
| `Toast` | Top-right notification: icon + message + optional action button |
| `Badge` | Tiny pill: text + background color (green-muted, red-muted, etc.) |
| `Chip` | Removable tag (used for filter selections) |
| `ProgressBar` | Thin animated bar (for backtest progress, data loading) |
| `Skeleton` | Shimmer loading placeholder matching element shape |
| `Spinner` | 24px rotating loader, used inside buttons and inline |
| `EmptyState` | Illustration + title + description + CTA button |
| `ErrorState` | Alert icon + error message + retry button |
| `Tooltip` | Shadcn tooltip, dark theme, 200ms delay |

### 6.5 Chart Components

| Component | Description |
|---|---|
| `CandlestickChart` | TradingView Lightweight Charts wrapper with full OHLCV rendering |
| `IndicatorOverlay` | Overlay layer for SMA, EMA, BB, volume indicators on chart |
| `SubChart` | Separate pane below chart for RSI, MACD, Stochastic, etc. |
| `VolumeChart` | Volume bar chart synced with main candlestick chart |
| `DrawingToolbar` | Vertical toolbar: trendline, horizontal, fib, rectangle, text |
| `TimeframeSelector` | Horizontal pill group: 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M |
| `ChartToolbar` | Top-of-chart toolbar: symbol, timeframe, chart type, indicators, fullscreen |
| `CrosshairInfo` | Floating OHLCV tooltip following crosshair position |
| `ChartTabBar` | Multi-chart tab system (new tab, close tab, rename) |
| `ChartLayoutSelector` | Grid button: 1×1, 1×2, 2×1, 2×2, 1×3, custom |

### 6.6 Trading Components

| Component | Description |
|---|---|
| `OrderForm` | Buy/Sell form: side toggle, type selector, qty, price, stop, submit |
| `OrderBook` | Bid/ask depth display with horizontal bar visualization |
| `PositionRow` | Symbol + qty + entry + current + P&L + close button |
| `TradeRow` | Symbol + side + qty + price + time + P&L |
| `BalanceCard` | Virtual balance + available margin + used margin |
| `RiskMeter` | Semicircle gauge showing portfolio risk level (low/mid/high) |

### 6.7 AI Components

| Component | Description |
|---|---|
| `SignalCard` | Direction badge + symbol + confidence bar + entry/target/stop |
| `ConfidenceBar` | Horizontal bar 0–100% with color gradient (red→amber→green) |
| `SentimentGauge` | Semicircle gauge: -1.0 (bearish) → +1.0 (bullish) |
| `PatternOverlay` | Chart annotation highlighting detected patterns |
| `AIInsightPanel` | Expandable panel with AI analysis text + supporting data |
| `ModelCard` | Model name + type + accuracy + last trained + status badge |
| `ChatMessage` | AI chat bubble with markdown rendering + embedded charts |

---

## 7. Page Hierarchy & Route Structure

```mermaid
graph TD
    Root["/"] --> Auth["(auth)"]
    Root --> App["(app) — Protected"]

    Auth --> Login["/login"]
    Auth --> Register["/register"]

    App --> Dashboard["/dashboard"]
    App --> Market["/market"]
    App --> Watchlists["/watchlists"]
    App --> Charts["/charts"]
    App --> ChartSymbol["/charts/[symbol]"]
    App --> Screener["/screener"]

    App --> AI["/ai"]
    App --> AIChat["/ai/chat"]
    App --> AIModels["/ai/models"]

    App --> Patterns["/patterns"]
    App --> News["/news"]
    App --> Calendar["/calendar"]

    App --> Options["/options"]
    App --> Greeks["/options/greeks"]
    App --> OI["/options/oi"]

    App --> Heatmap["/heatmap"]
    App --> VolumeProfile["/volume-profile"]
    App --> Sectors["/sectors"]
    App --> Global["/global"]

    App --> Trading["/trading"]
    App --> Orders["/trading/orders"]
    App --> TradeHistory["/trading/history"]
    App --> Portfolio["/portfolio"]

    App --> Backtest["/backtest"]
    App --> BacktestDetail["/backtest/[id]"]
    App --> Strategy["/strategy"]

    App --> Performance["/analytics/performance"]
    App --> Risk["/analytics/risk"]

    App --> Settings["/settings"]
    App --> Profile["/profile"]
    App --> Subscription["/subscription"]
    App --> Notifications["/notifications"]
    App --> Logs["/logs"]
    App --> Admin["/admin"]
```

---

## 8. State Flow Architecture

```mermaid
graph LR
    subgraph "Server State (TanStack Query)"
        SQ1["Market Data Queries"]
        SQ2["Portfolio Queries"]
        SQ3["News Queries"]
        SQ4["Backtest Queries"]
        SQ5["AI Signal Queries"]
    end

    subgraph "Client State (Zustand)"
        CS1["marketStore — active symbol, live prices"]
        CS2["tradingStore — open orders, positions"]
        CS3["portfolioStore — holdings, balance"]
        CS4["aiStore — signals, model status"]
        CS5["uiStore — sidebar, theme, layout, panels"]
        CS6["authStore — user, tokens"]
    end

    subgraph "Transient State (Component)"
        TS1["Form values"]
        TS2["Dropdown open/close"]
        TS3["Chart interaction mode"]
    end

    subgraph "Persistent (localStorage)"
        PS1["Panel sizes"]
        PS2["Watchlist order"]
        PS3["Chart preferences"]
        PS4["Theme preference"]
        PS5["Sidebar collapsed"]
    end

    SQ1 -->|"hydrate"| CS1
    SQ2 -->|"hydrate"| CS3
    CS5 -->|"persist"| PS1 & PS4 & PS5
```

### State Update Triggers

| Trigger | State Updated | Source |
|---|---|---|
| WebSocket `price_update` | `marketStore.prices[symbol]` | WS Manager |
| WebSocket `signal_generated` | `aiStore.signals` | WS Manager |
| WebSocket `order_filled` | `tradingStore.orders`, `portfolioStore` | WS Manager |
| User action: place order | `tradingStore.orders` → API → WS confirm | User |
| User action: resize panel | `uiStore.panelSizes` → localStorage | User |
| Page mount | TanStack Query fetch → cache | Router |
| Timer (30s) | TanStack Query refetch stale data | Background |

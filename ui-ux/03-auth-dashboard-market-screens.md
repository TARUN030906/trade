# TradeMind AI — Auth, Dashboard & Market Screens

---

## 1. Login Screen (`/login`)

### Layout

Full-screen centered form over a subtle animated background (low-opacity particle network or slow-panning gradient).

### Wireframe

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│         ┌─────────────────────────┐                  │
│         │    [TradeMind AI Logo]  │                  │
│         │    "AI-Powered Trading" │                  │
│         │                         │                  │
│         │  ┌───────────────────┐  │                  │
│         │  │ Email             │  │                  │
│         │  └───────────────────┘  │                  │
│         │  ┌───────────────────┐  │                  │
│         │  │ Password      [👁] │  │                  │
│         │  └───────────────────┘  │                  │
│         │  □ Remember me          │                  │
│         │                         │                  │
│         │  [    Sign In        ]  │  ← Blue accent   │
│         │                         │                  │
│         │  ── OR ──               │                  │
│         │  [  Google  ] [GitHub]  │                  │
│         │                         │                  │
│         │  Don't have an account? │                  │
│         │  Register →             │                  │
│         └─────────────────────────┘                  │
│                                                      │
│  ┌────────────────────────────────────────────────┐  │
│  │  Live market ticker strip (scrolling)          │  │
│  └────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────┘
```

### Component Tree

```
LoginPage
├── AnimatedBackground       — Subtle particle/gradient bg
├── LoginCard (glass-panel)
│   ├── Logo + Tagline
│   ├── LoginForm
│   │   ├── EmailInput
│   │   ├── PasswordInput (with visibility toggle)
│   │   ├── RememberMeCheckbox
│   │   ├── ForgotPasswordLink
│   │   └── SubmitButton (loading spinner on submit)
│   ├── SocialDivider ("or continue with")
│   ├── SocialButtons (Google, GitHub)
│   └── RegisterLink
└── TickerStrip              — Live scrolling market prices
```

### Interactions

- Focus animation on input fields (border glow)
- Button loading state with spinner
- Error shake animation on invalid credentials
- Success → redirect with fade transition

---

## 2. Register Screen (`/register`)

Same layout as login with additional fields:

```
RegisterCard
├── Logo + Tagline
├── RegisterForm
│   ├── FullNameInput
│   ├── EmailInput
│   ├── PasswordInput (strength meter bar below)
│   ├── ConfirmPasswordInput
│   ├── TermsCheckbox
│   └── SubmitButton
├── SocialButtons
└── LoginLink
```

---

## 3. Dashboard (`/dashboard`)

### Layout (Bento Grid)

```
┌────────────────────────────────────────────────────────────────────┐
│  Welcome Back, {name}        Paper Balance: ₹10,00,000    [Notif] │
├────────────────┬───────────────────────┬───────────────────────────┤
│                │                       │                           │
│  Portfolio     │  Market Summary       │  AI Confidence            │
│  Summary       │  ┌───┐ ┌───┐ ┌───┐  │  ┌────────────────────┐   │
│  ┌──────────┐  │  │NIf│ │BNk│ │S&P│  │  │ Overall: 72% Bull  │   │
│  │ ₹10.12L  │  │  │+1%│ │-.5│ │+.2│  │  │ ▓▓▓▓▓▓▓░░░ 72%    │   │
│  │ +₹12,345 │  │  └───┘ └───┘ └───┘  │  │ Top Signal: AAPL ↑ │   │
│  │ +1.23%   │  │                       │  └────────────────────┘   │
│  └──────────┘  │  Market Open ●        │                           │
│                │                       │                           │
├────────────────┴───────────────────────┴───────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────┬─────────────────────────────────┐│
│  │  Open Positions (table)     │  Recent AI Signals              ││
│  │  AAPL  100  +2.3%  ₹12.4K  │  ┌─ AAPL ↑ 78% ──────────┐    ││
│  │  TSLA   50  -0.8%  -₹2.1K  │  │  "Strong bullish setup" │    ││
│  │  MSFT   75  +1.1%  ₹5.6K   │  └─────────────────────────┘    ││
│  │  [View all →]               │  ┌─ NVDA ↑ 65% ──────────┐    ││
│  │                              │  │  "Breakout potential"   │    ││
│  │                              │  └─────────────────────────┘    ││
│  └──────────────────────────────┴─────────────────────────────────┘│
│                                                                    │
│  ┌──────────────────┬─────────────────┬───────────────────────────┐│
│  │  Top Gainers     │  Top Losers     │  News Headlines           ││
│  │  NVDA  +4.2%  ▲  │  META -2.1% ▼  │  ● Fed holds rates...    ││
│  │  AMD   +3.8%  ▲  │  NFLX -1.8% ▼  │  ● AAPL beats Q4...     ││
│  │  TSMC  +3.1%  ▲  │  BABA -1.5% ▼  │  ● Oil prices surge...   ││
│  │  AMZN  +2.9%  ▲  │  PYPL -1.2% ▼  │  ● Tech sector rally…   ││
│  └──────────────────┴─────────────────┴───────────────────────────┘│
│                                                                    │
│  ┌──────────────────────┬──────────────────┬──────────────────────┐│
│  │  Market Breadth      │  FII/DII Flow    │  Upcoming Events     ││
│  │  Advances: 1,245     │  FII: +₹2,345 Cr │  FOMC Meeting 14:30 ││
│  │  Declines: 856       │  DII: +₹1,123 Cr │  AAPL Earnings 23:00││
│  │  A/D Ratio: 1.45     │  Net: +₹3,468 Cr │  GDP Data Fri 08:30 ││
│  │  [▓▓▓▓▓▓░░░ 59%]    │                   │                     ││
│  └──────────────────────┴──────────────────┴──────────────────────┘│
│                                                                    │
│  ┌────────────────────────────────────────────────────────────────┐│
│  │  Recent Activity (timeline)                                    ││
│  │  ○ 14:32 — Order filled: BUY AAPL × 100 @ ₹175.42            ││
│  │  ○ 14:28 — AI Signal: NVDA ↑ confidence 78%                  ││
│  │  ○ 14:15 — Backtest completed: "Momentum Strategy" Sharpe 1.8││
│  └────────────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
DashboardPage
├── DashboardHeader
│   ├── WelcomeText
│   ├── PaperBalanceDisplay (mono-xl)
│   └── QuickActions (Place Order, New Watchlist)
│
├── BentoGrid (responsive CSS grid)
│   ├── PortfolioSummaryCard
│   │   ├── TotalValue (mono-xl + sparkline)
│   │   ├── DayPnL (ChangeIndicator)
│   │   └── AllocationDonut (mini)
│   │
│   ├── MarketSummaryCard
│   │   ├── IndexTickers (Nifty, Bank Nifty, S&P, Nasdaq)
│   │   └── MarketStatusBadge
│   │
│   ├── AIConfidenceCard
│   │   ├── OverallSentimentGauge
│   │   ├── TopSignal (SignalCard mini)
│   │   └── "View AI Analysis →"
│   │
│   ├── OpenPositionsTable (compact DataTable)
│   │   └── PositionRow (×n, max 5 shown)
│   │
│   ├── RecentSignalsList
│   │   └── SignalCard (mini) ×3
│   │
│   ├── TopMoversPanel
│   │   ├── GainersTab → TickerRow ×5
│   │   └── LosersTab → TickerRow ×5
│   │
│   ├── NewsHeadlinesCard
│   │   └── NewsItem (headline + time + sentiment dot) ×5
│   │
│   ├── MarketBreadthCard
│   │   ├── AdvanceDeclineBar
│   │   └── ADRatioDisplay
│   │
│   ├── FIIDIIFlowCard
│   │   ├── FlowBar (FII vs DII)
│   │   └── NetFlowValue
│   │
│   ├── EconomicEventsCard
│   │   └── EventRow (time + event + impact indicator) ×3
│   │
│   └── RecentActivityTimeline
│       └── ActivityItem (icon + text + timestamp) ×5
```

---

## 4. Market Watch (`/market`)

### Layout

```
┌────────────────────────────────────────────────────────────────────┐
│  Market Watch        [Search] [Filters ▾] [View: List|Card|Grid]  │
├──────────────┬─────────────────────────────────────────────────────┤
│  Segments    │  Stock Table (virtualized)                          │
│  ┌────────┐  │  ┌───────────────────────────────────────────────┐  │
│  │ All    │  │  │ Symbol  LTP    Change  %Chg  Vol   High  Low │  │
│  │ Nifty50│  │  │ AAPL  175.42  +2.31  +1.3%  12M  177.  173. │  │
│  │ BankNf │  │  │ TSLA  242.10  -1.22  -0.5%  8M   245.  240. │  │
│  │ IT     │  │  │ MSFT  378.90  +3.45  +0.9%  5M   380.  375. │  │
│  │ Pharma │  │  │ NVDA  485.50  +12.3  +2.6%  15M  490.  472. │  │
│  │ Auto   │  │  │ ...                                           │  │
│  │ Energy │  │  └───────────────────────────────────────────────┘  │
│  │ Metals │  │                                                     │
│  │ FMCG   │  │  ┌──────────────────────────────────────────────┐  │
│  │────────│  │  │  Detail Panel (appears on row click)         │  │
│  │ Custom │  │  │  MiniChart │ Key Stats │ Quick Trade │ AI    │  │
│  │ + New  │  │  └──────────────────────────────────────────────┘  │
│  └────────┘  │                                                     │
└──────────────┴─────────────────────────────────────────────────────┘
```

### Component Tree

```
MarketWatchPage
├── PageHeader
│   ├── Title
│   ├── SearchInput (symbol filter)
│   ├── SegmentFilter (dropdown)
│   └── ViewToggle (List / Card / Grid)
│
├── PanelGroup (horizontal split)
│   ├── SegmentSidebar (240px)
│   │   ├── SegmentList
│   │   │   └── SegmentItem (×n, active highlight)
│   │   └── CreateSegmentButton
│   │
│   └── StockTablePanel
│       ├── DataTable (virtualized, sortable columns)
│       │   ├── ColumnHeader (Symbol, LTP, Change, %Chg, Volume, High, Low, Sparkline)
│       │   └── StockRow (×n)
│       │       ├── SymbolCell (logo + symbol + name)
│       │       ├── PriceDisplay (mono, flash animation)
│       │       ├── ChangeIndicator
│       │       ├── VolumeCell (formatted)
│       │       ├── SparklineChart (24h)
│       │       └── QuickActionButtons (Star, Chart, Trade)
│       │
│       └── StockDetailSheet (slides up on row click)
│           ├── MiniChart (1D default)
│           ├── KeyStats (Open, High, Low, Close, 52W H/L, PE, MarketCap)
│           ├── QuickTradeForm (Buy/Sell, Qty, Submit)
│           └── AISnapshot (sentiment + confidence)
```

---

## 5. Watchlists (`/watchlists`)

### Layout

```
┌────────────────────────────────────────────────────────────────────┐
│  My Watchlists      [+ New Watchlist]                              │
├──────────────┬─────────────────────────────────────────────────────┤
│  Watchlists  │  Watchlist Detail                                   │
│  ┌────────┐  │  ┌───────────────────────────────────────────────┐  │
│  │▸ Tech  │  │  │ Tech Stocks (8 symbols)    [Edit] [Delete]   │  │
│  │  Movers│  │  │                                               │  │
│  │  AI    │  │  │  Symbol  LTP     Change    Volume  Sparkline  │  │
│  │  Pharma│  │  │  AAPL   175.42   +1.3%     12M    ──╱──      │  │
│  │  Custom│  │  │  MSFT   378.90   +0.9%     5M     ──╱──      │  │
│  │        │  │  │  NVDA   485.50   +2.6%     15M    ──╱──      │  │
│  └────────┘  │  │  [+ Add Symbol]                               │  │
│              │  └───────────────────────────────────────────────┘  │
└──────────────┴─────────────────────────────────────────────────────┘
```

### Component Tree

```
WatchlistPage
├── PageHeader
│   ├── Title
│   └── CreateWatchlistButton → Modal
│
├── PanelGroup
│   ├── WatchlistSidebar
│   │   └── WatchlistItem (×n, drag-to-reorder)
│   │       ├── WatchlistName
│   │       ├── SymbolCount badge
│   │       └── ContextMenu (Rename, Delete)
│   │
│   └── WatchlistDetail
│       ├── WatchlistHeader (name, count, edit, delete)
│       ├── DataTable
│       │   └── WatchlistRow (×n, drag-to-reorder)
│       │       ├── DragHandle
│       │       ├── SymbolCell
│       │       ├── PriceDisplay
│       │       ├── ChangeIndicator
│       │       ├── SparklineChart
│       │       └── RemoveButton
│       └── AddSymbolInput (autocomplete search)
```

---

## 6. Global Markets (`/global`)

### Component Tree

```
GlobalMarketsPage
├── WorldMapHero
│   └── InteractiveWorldMap (regions clickable, colored by performance)
│
├── RegionTabs (Americas | Europe | Asia-Pacific | Commodities | Crypto | Forex)
│
├── IndexGrid (responsive grid of IndexCards)
│   └── IndexCard
│       ├── FlagIcon + IndexName
│       ├── PriceDisplay (mono)
│       ├── ChangeIndicator
│       ├── SparklineChart (5D)
│       └── MarketStatusDot (open/closed)
│
├── CommoditiesRow
│   └── CommodityTicker (Gold, Silver, Oil, Natural Gas)
│
└── ForexGrid
    └── CurrencyPairCard (EUR/USD, GBP/USD, USD/JPY, USD/INR)
```

---

## 7. Heatmap (`/heatmap`)

### Layout

Full-screen treemap visualization (like finviz.com).

```
┌────────────────────────────────────────────────────────────────────┐
│  Heatmap   [Index: Nifty50 ▾] [Metric: %Change ▾] [Period: 1D ▾]│
├────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────┐│
│  │                                                                ││
│  │   ┌───────────┬──────┬────────┐ ┌──────┬──────┐ ┌──────────┐ ││
│  │   │           │      │        │ │      │      │ │          │ ││
│  │   │   AAPL    │ MSFT │  AMZN  │ │ TSLA │ NVDA │ │  META    │ ││
│  │   │   +1.3%   │+0.9% │  +0.5% │ │-0.5% │+2.6% │ │  -2.1%  │ ││
│  │   │  (green)  │(grn) │ (grn)  │ │(red) │(grn) │ │  (red)  │ ││
│  │   │           │      │        │ │      │      │ │          │ ││
│  │   └───────────┴──────┴────────┘ └──────┴──────┘ └──────────┘ ││
│  │   ┌────────┬────────┐ ┌──────────────┬──────┬──────┐         ││
│  │   │  GOOGL │  JPM   │ │     JNJ      │  V   │  MA  │         ││
│  │   │ +0.8%  │ -0.3%  │ │    +0.2%     │+0.6% │+0.4% │         ││
│  │   └────────┴────────┘ └──────────────┴──────┴──────┘         ││
│  │                                                                ││
│  └────────────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
HeatmapPage
├── HeatmapToolbar
│   ├── IndexSelector (Nifty50, BankNifty, S&P500, sectoral)
│   ├── MetricSelector (%Change, Volume, MarketCap, PE)
│   └── PeriodSelector (1D, 1W, 1M, 3M, YTD)
│
├── TreemapCanvas
│   └── HeatmapCell (×n)
│       ├── SymbolLabel
│       ├── ChangeLabel
│       └── bg-color: interpolate(red→neutral→green)
│
└── HeatmapTooltip (on hover)
    ├── SymbolName + FullName
    ├── Price + Change
    ├── Volume
    └── MiniChart
```

---

## 8. Sector Analysis (`/sectors`)

### Component Tree

```
SectorAnalysisPage
├── SectorPerformanceGrid
│   └── SectorCard (×n: IT, Pharma, Auto, Bank, Energy, Metals, FMCG, Realty)
│       ├── SectorName
│       ├── ChangeIndicator
│       ├── SparklineChart (1M)
│       └── TopConstituent (best/worst performer)
│
├── SectorRotationChart
│   └── MermaidBubbleChart (relative performance vs momentum)
│
├── SectorDetailPanel (on card click)
│   ├── SectorHeader + Description
│   ├── ConstituentTable (DataTable)
│   ├── SectorChart (1M candlestick)
│   └── AIInsight (sector outlook)
```

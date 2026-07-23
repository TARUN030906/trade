# TradeMind AI — AI, News & Options Screens

---

## 1. AI Analysis Dashboard (`/ai`)

### Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│  AI Analysis    [Model: All ▾]  [Timeframe: 1D ▾]  [Refresh ↻]    │
├──────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────┬────────────────────────────────────┐│
│  │  Overall Market Sentiment   │   AI Confidence Distribution      ││
│  │  ┌──────────────────────┐   │   [histogram: signal confidences] ││
│  │  │  Semicircle Gauge    │   │                                    ││
│  │  │  Bullish 68%         │   │   Avg Confidence: 72%              ││
│  │  └──────────────────────┘   │   Signals Today: 14                ││
│  │  Strong Buy: 5 │ Buy: 7     │   Accuracy (30D): 61.2%           ││
│  │  Neutral: 3 │ Sell: 2       │                                    ││
│  └─────────────────────────────┴────────────────────────────────────┘│
│                                                                      │
│  Active Signals                                  [View: Card │ List] │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────────────┐ │
│  │ ▲ AAPL       │ │ ▲ NVDA       │ │ ▼ META       │ │ ▲ MSFT     │ │
│  │ BUY · 78%    │ │ BUY · 72%    │ │ SELL · 65%   │ │ BUY · 69%  │ │
│  │ Entry: 175   │ │ Entry: 485   │ │ Entry: 340   │ │ Entry: 379 │ │
│  │ Target: 182  │ │ Target: 510  │ │ Target: 320  │ │ Target: 395│ │
│  │ Stop: 170    │ │ Stop: 472    │ │ Stop: 352    │ │ Stop: 370  │ │
│  │ R:R 1:2.3    │ │ R:R 1:1.9    │ │ R:R 1:1.7    │ │ R:R 1:2.8 │ │
│  │ [View Chart] │ │ [View Chart] │ │ [View Chart] │ │ [View]     │ │
│  └──────────────┘ └──────────────┘ └──────────────┘ └────────────┘ │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────────┐│
│  │  AI Insight Panel (expandable per signal)                        ││
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ││
│  │  📊 Detected Patterns: Head & Shoulders (82%), Rising Wedge      ││
│  │  📈 Indicator Confluence: RSI oversold + MACD bullish cross      ││
│  │  📰 News Impact: Positive earnings beat (+3.2% beat estimate)    ││
│  │  ⚠️  Risk Score: 3/10 (Low)                                      ││
│  │  🎯 Confidence: 78% (High) — based on 5 model consensus          ││
│  │  🔄 Historical Similar Setups: 12 found, 67% win rate            ││
│  │  💡 Suggested Paper Trade: BUY 100 shares @ market, SL ₹170      ││
│  └──────────────────────────────────────────────────────────────────┘│
│                                                                      │
│  Signal History                                                      │
│  ┌──────────────────────────────────────────────────────────────────┐│
│  │  Date    │ Symbol │ Direction │ Confidence │ Result │ P&L       ││
│  │  Jul 15  │ AAPL   │ BUY ▲     │ 78%        │ ✓ Win  │ +2.3%    ││
│  │  Jul 14  │ TSLA   │ SELL ▼    │ 65%        │ ✗ Loss │ -1.1%    ││
│  └──────────────────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
AIAnalysisPage
├── PageHeader (title + filters)
├── OverviewRow
│   ├── MarketSentimentCard
│   │   ├── SentimentGauge (semicircle)
│   │   └── SignalSummaryRow (strong buy/buy/neutral/sell/strong sell counts)
│   └── ConfidenceDistributionCard
│       ├── HistogramChart
│       └── StatsRow (avg confidence, signals today, accuracy)
│
├── SignalGrid (responsive card grid)
│   └── SignalCard (×n)
│       ├── DirectionBadge (▲ BUY green / ▼ SELL red)
│       ├── SymbolName
│       ├── ConfidenceBar (0–100%)
│       ├── EntryPrice / TargetPrice / StopLoss
│       ├── RiskRewardRatio
│       └── ViewChartButton
│
├── AIInsightPanel (expandable)
│   ├── DetectedPatterns
│   ├── IndicatorConfluence
│   ├── NewsImpact
│   ├── RiskScore (gauge)
│   ├── ConfidenceBreakdown (per-model bars)
│   ├── HistoricalSimilarSetups
│   └── SuggestedPaperTrade
│
└── SignalHistoryTable (DataTable, paginated)
```

---

## 2. AI Chat (`/ai/chat`)

### Layout

```
┌──────────────────────────────────────────────────────────────────┐
│  AI Assistant       [New Chat] [History ▾]                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  🤖 TradeMind AI                                14:30     │  │
│  │  ┌──────────────────────────────────────────────────────┐  │  │
│  │  │ Based on my analysis of AAPL:                        │  │  │
│  │  │                                                      │  │  │
│  │  │ **Technical Setup**: Bullish flag pattern on 1D      │  │  │
│  │  │ chart with RSI at 58 (neutral-bullish).              │  │  │
│  │  │                                                      │  │  │
│  │  │ **Sentiment**: Positive (0.72) — recent earnings     │  │  │
│  │  │ beat driving sentiment.                              │  │  │
│  │  │                                                      │  │  │
│  │  │ [Embedded MiniChart: AAPL 1D with annotations]       │  │  │
│  │  │                                                      │  │  │
│  │  │ **Confidence**: 74% BUY                              │  │  │
│  │  │ **Risk/Reward**: 1:2.3                               │  │  │
│  │  └──────────────────────────────────────────────────────┘  │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  👤 You                                          14:32     │  │
│  │  "What about the risk if earnings miss next quarter?"      │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  🤖 TradeMind AI                     ● ● ● (typing)       │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
├──────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────┬───────┐  │
│  │ Ask about any symbol, strategy, or market...      │  ➤   │  │
│  └────────────────────────────────────────────────────┴───────┘  │
│  Quick prompts: [Analyze AAPL] [Market outlook] [Risk report]    │
└──────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
AIChatPage
├── ChatHeader
│   ├── Title
│   ├── NewChatButton
│   └── ChatHistoryDropdown
│
├── ChatMessageList (scrollable)
│   └── ChatMessage (×n)
│       ├── Avatar (AI / User)
│       ├── MessageContent (markdown rendered)
│       │   ├── Text paragraphs
│       │   ├── EmbeddedMiniChart (inline chart)
│       │   ├── DataTable (inline)
│       │   ├── SignalCard (inline)
│       │   └── CodeBlock (for strategy formulas)
│       ├── Timestamp
│       └── ReactionButtons (helpful / not helpful)
│
├── TypingIndicator (animated dots)
│
└── ChatInput
    ├── TextArea (auto-grow, Shift+Enter for newline)
    ├── SendButton
    └── QuickPromptChips (suggested queries)
```

---

## 3. News Dashboard (`/news`)

### Component Tree

```
NewsDashboardPage
├── NewsToolbar
│   ├── SearchInput
│   ├── SourceFilter (multi-select)
│   ├── SentimentFilter (Positive / Neutral / Negative)
│   └── DateRangePicker
│
├── NewsLayout (2-column)
│   ├── FeaturedNewsHero
│   │   ├── HeroImage (or gradient placeholder)
│   │   ├── Headline
│   │   ├── Source + TimeAgo
│   │   └── SentimentBadge
│   │
│   ├── NewsFeedList
│   │   └── NewsCard (×n)
│   │       ├── Thumbnail (optional)
│   │       ├── Headline (2-line clamp)
│   │       ├── Source + TimeAgo
│   │       ├── SentimentBadge (green/gray/red pill)
│   │       ├── RelatedSymbols (symbol chips)
│   │       └── onClick → NewsDetailSheet
│   │
│   └── SentimentSidebar (280px)
│       ├── MarketSentimentGauge
│       ├── SentimentTrendChart (7D line chart)
│       ├── TopBullishSymbols (mini list)
│       └── TopBearishSymbols (mini list)
│
└── NewsDetailSheet (right slide-in)
    ├── FullArticleContent
    ├── SentimentAnalysis (score bar)
    ├── RelatedSymbols + ImpactAssessment
    └── RelatedArticles
```

---

## 4. Economic Calendar (`/calendar`)

### Component Tree

```
EconomicCalendarPage
├── CalendarToolbar
│   ├── DateNavigator (← Today →)
│   ├── ViewToggle (Day | Week | Month | List)
│   ├── CountryFilter (US, IN, EU, JP, etc.)
│   └── ImpactFilter (High | Medium | Low)
│
├── CalendarGrid (or ListView)
│   └── EventRow (×n)
│       ├── TimeColumn (14:30 IST)
│       ├── CountryFlag
│       ├── EventName ("FOMC Rate Decision")
│       ├── ImpactDots (●●● High, ●●○ Med, ●○○ Low)
│       ├── PreviousValue
│       ├── ForecastValue
│       ├── ActualValue (when released, flash animation)
│       └── ExpandArrow → EventDetail
│
└── EventDetail (expandable row)
    ├── Description
    ├── HistoricalChart (last 10 releases)
    ├── MarketImpactForecast (AI)
    └── AffectedSymbols
```

---

## 5. Option Chain (`/options`)

### Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│  Option Chain   [Symbol: NIFTY ▾]  [Expiry: Jul 25 ▾]  [Strikes ▾] │
├──────────────────────────────────────────────────────────────────────┤
│  Spot: 19,842.75    Change: +0.8%    IV: 14.2%    PCR: 1.23         │
├──────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────┬────────┬─────────────────────────────┐   │
│  │      CALLS             │ Strike │         PUTS                │   │
│  ├────────────────────────┤        ├─────────────────────────────┤   │
│  │  OI    Vol  LTP  Chg   │        │  LTP   Chg   Vol   OI      │   │
│  │  12K   5K   245  +12   │ 19700  │  102   -8    3K    8K      │   │
│  │  25K   8K   185  +18   │ 19800  │  142   -12   6K    15K     │   │
│  │ ▓45K  12K   128  +22   │ 19900  │  186   -15  10K    22K     │   │ ← ATM highlighted
│  │  18K   6K    82  +8    │ 20000  │  238   -5    8K    30K▓    │   │
│  │  10K   3K    48  +3    │ 20100  │  305   +2    4K    18K     │   │
│  └────────────────────────┴────────┴─────────────────────────────┘   │
│                                                                      │
│  ┌────────────────────────┬──────────────────────────────────────┐   │
│  │  OI Change Chart       │  IV Smile Chart                      │   │
│  │  (bar chart: strike    │  (line: IV vs strike)                │   │
│  │   vs OI change)        │                                      │   │
│  └────────────────────────┴──────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
OptionChainPage
├── OptionHeader
│   ├── SymbolSelector
│   ├── ExpirySelector (tab-style pills)
│   └── StrikeRangeSelector (slider or dropdown)
│
├── SpotInfoBar
│   ├── SpotPrice + Change
│   ├── ImpliedVolatility
│   └── PutCallRatio
│
├── OptionChainTable (dual-sided)
│   ├── CallsSection (left)
│   │   └── OptionRow (×n per strike)
│   │       ├── OI (with bar background proportional to max OI)
│   │       ├── OIChange (green/red)
│   │       ├── Volume
│   │       ├── LTP + Change
│   │       └── ITM highlighting (background tint)
│   ├── StrikeColumn (center, highlighted ATM)
│   └── PutsSection (right, mirrored)
│
├── AnalyticsRow
│   ├── OIChangeChart (bar chart)
│   └── IVSmileChart (line chart)
│
└── OptionDetailSheet (on cell click)
    ├── GreeksDisplay (Delta, Gamma, Theta, Vega, Rho)
    ├── PayoffChart
    └── QuickTradeForm
```

---

## 6. Greeks Analysis (`/options/greeks`)

### Component Tree

```
GreeksPage
├── SymbolSelector + ExpirySelector
├── GreeksSummaryGrid
│   └── GreekCard (×5: Delta, Gamma, Theta, Vega, Rho)
│       ├── GreekName + Icon
│       ├── CurrentValue (large mono)
│       ├── ChangeIndicator
│       └── MiniChart (Greek value over last 5 sessions)
│
├── Greeks3DChart
│   └── Surface plot: Greek value vs Strike vs Expiry
│
├── GreeksTable (DataTable)
│   └── Row per strike: all Greeks columns
│
└── PayoffSimulator
    ├── StrategyBuilder (add legs)
    ├── PayoffChart (line chart: P&L vs underlying price)
    └── BreakevenDisplay
```

---

## 7. OI Analysis (`/options/oi`)

### Component Tree

```
OIAnalysisPage
├── SymbolSelector + ExpirySelector
├── OIOverviewCards
│   ├── TotalCallOI + change
│   ├── TotalPutOI + change
│   ├── PCR (Put Call Ratio) gauge
│   └── MaxPain value
│
├── OICharts (2×2 grid)
│   ├── OIByStrike (grouped bar: Call OI vs Put OI per strike)
│   ├── OIChangeByStrike (bar chart: OI build-up/unwinding)
│   ├── OITrend (line: total OI over last 10 sessions)
│   └── MaxPainChart (inverted: pain value per strike)
│
├── OIInterpretation (AI-powered)
│   └── AIInsightPanel
│       ├── "Call writing concentrated at 20000 — strong resistance"
│       ├── "Put unwinding below 19800 — support weakening"
│       └── "Max pain at 19900 — expected expiry target"
│
└── LiveOITracker (real-time OI change ticker)
```

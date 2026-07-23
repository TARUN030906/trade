# TradeMind AI — Paper Trading, Portfolio & Analytics Screens

---

## 1. Paper Trading Console (`/trading`)

### Layout

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Paper Trading    Virtual Balance: ₹10,00,000   P&L: +₹12,345 (+1.23%) │
│                   Available: ₹8,42,100   Margin Used: ₹1,57,900         │
├────────────┬─────────────────────────────────────────────────────────────┤
│            │                                                             │
│  Order     │  ┌──────────────────────────────────────────────────────┐  │
│  Form      │  │  Open Positions (live updating)                      │  │
│  ┌──────┐  │  │  ┌───────────────────────────────────────────────┐   │  │
│  │Symbol│  │  │  │ Symbol│ Qty │ Entry  │ LTP   │ P&L    │ %    │   │  │
│  │AAPL ▾│  │  │  │ AAPL  │ 100 │ 173.10 │175.42 │+₹232  │+1.3% │   │  │
│  │      │  │  │  │ TSLA  │  50 │ 243.30 │242.10 │ -₹60  │-0.5% │   │  │
│  │[BUY] │  │  │  │ MSFT  │  75 │ 375.40 │378.90 │+₹262  │+0.9% │   │  │
│  │[SELL]│  │  │  └───────────────────────────────────────────────┘   │  │
│  │      │  │  │                                                      │  │
│  │Type  │  │  ├──────────────────────────────────────────────────────┤  │
│  │Market│  │  │  Closed Positions (today)                            │  │
│  │      │  │  │  ┌────────────────────────────────────────────────┐  │  │
│  │Qty   │  │  │  │ NVDA │ BUY 50 → SELL 50 │ +₹450 │ +1.8%     │  │  │
│  │ 100  │  │  │  │ AMD  │ BUY 30 → SELL 30 │ -₹120 │ -0.6%     │  │  │
│  │      │  │  │  └────────────────────────────────────────────────┘  │  │
│  │Price │  │  │                                                      │  │
│  │Market│  │  ├──────────────────────────────────────────────────────┤  │
│  │      │  │  │  Performance Summary (today)                         │  │
│  │SL    │  │  │  ┌────────┬────────┬────────┬────────┐               │  │
│  │₹170  │  │  │  │Realized│Unreal. │ Win%   │ Trades │               │  │
│  │      │  │  │  │+₹330   │+₹434   │ 60%    │ 5      │               │  │
│  │TP    │  │  │  └────────┴────────┴────────┴────────┘               │  │
│  │₹182  │  │  │                                                      │  │
│  │      │  │  ├──────────────────────────────────────────────────────┤  │
│  │Risk% │  │  │  Trade Journal (notes per trade)                     │  │
│  │ 2.1% │  │  │  "Entered AAPL on bullish flag + AI signal"         │  │
│  │      │  │  │  [+ Add Note]                                        │  │
│  │[PLACE│  │  │                                                      │  │
│  │ORDER]│  │  │                                                      │  │
│  └──────┘  │  └──────────────────────────────────────────────────────┘  │
└────────────┴─────────────────────────────────────────────────────────────┘
```

### Component Tree

```
PaperTradingPage
├── TradingHeader
│   ├── PageTitle
│   ├── BalanceCard
│   │   ├── VirtualBalance (mono-xl)
│   │   ├── AvailableMargin
│   │   └── DayPnL (ChangeIndicator)
│   └── EditCapitalButton → Modal
│       ├── CapitalInput
│       └── ResetButton (reset all positions)
│
├── PanelGroup (horizontal: 320px form | remaining content)
│   ├── OrderFormPanel
│   │   ├── SymbolSearchInput
│   │   ├── SideToggle (BUY | SELL, green/red)
│   │   ├── OrderTypeSelect (Market, Limit, Stop, Stop-Limit)
│   │   ├── QuantityInput (NumberInput with stepper)
│   │   ├── PriceInput (disabled for Market)
│   │   ├── StopLossInput (optional)
│   │   ├── TakeProfitInput (optional)
│   │   ├── RiskCalculator
│   │   │   ├── RiskPercent (% of portfolio)
│   │   │   ├── RiskAmount (absolute)
│   │   │   └── RiskRewardRatio
│   │   ├── OrderSummary (estimated total, margin required)
│   │   └── PlaceOrderButton (loading state on submit)
│   │
│   └── ContentPanel
│       ├── TabBar (Open Positions | Closed | Performance | Journal)
│       │
│       ├── OpenPositionsTab
│       │   └── PositionTable (DataTable)
│       │       └── PositionRow (×n)
│       │           ├── SymbolCell
│       │           ├── Quantity
│       │           ├── AvgEntryPrice (mono)
│       │           ├── CurrentPrice (mono, flash animation)
│       │           ├── UnrealizedPnL (ChangeIndicator)
│       │           ├── PnLPercent
│       │           └── CloseButton (confirm dialog)
│       │
│       ├── ClosedPositionsTab
│       │   └── ClosedPositionTable
│       │       └── ClosedRow (entry → exit, realized P&L)
│       │
│       ├── PerformanceSummaryTab
│       │   ├── StatCardRow (Realized P&L, Unrealized, Win%, Trades)
│       │   ├── EquityCurveChart (line chart over time)
│       │   └── DailyPnLChart (bar chart)
│       │
│       └── TradeJournalTab
│           └── JournalEntryList
│               └── JournalEntry (trade ref + notes + tags)
```

---

## 2. Orders (`/trading/orders`)

### Component Tree

```
OrdersPage
├── OrderTabs (All | Open | Filled | Cancelled)
├── OrderTable (DataTable, filterable)
│   └── OrderRow (×n)
│       ├── OrderID (truncated, copy button)
│       ├── SymbolCell
│       ├── SideBadge (BUY green / SELL red)
│       ├── TypeBadge (Market / Limit / Stop)
│       ├── Quantity
│       ├── Price (limit/stop price)
│       ├── FilledPrice (mono, if filled)
│       ├── StatusBadge (Open amber / Filled green / Cancelled gray)
│       ├── Timestamp
│       └── CancelButton (if open)
│
└── OrderDetailSheet (on row click)
    ├── OrderSummary (all fields)
    ├── FillDetails (price, quantity, slippage, commission)
    ├── LinkedPosition (if any)
    └── Timeline (Placed → Filled/Cancelled)
```

---

## 3. Trade History (`/trading/history`)

### Component Tree

```
TradeHistoryPage
├── HistoryToolbar
│   ├── DateRangePicker
│   ├── SymbolFilter
│   ├── SideFilter (Buy/Sell)
│   └── ExportButton (CSV)
│
├── TradeTable (DataTable)
│   └── TradeRow (×n)
│       ├── Timestamp
│       ├── SymbolCell
│       ├── SideBadge
│       ├── Quantity
│       ├── Price (mono)
│       ├── Commission
│       ├── RealizedPnL (ChangeIndicator)
│       └── CumulativePnL
│
└── TradeSummaryFooter
    ├── TotalTrades
    ├── TotalP&L
    ├── WinRate
    └── AvgTradeReturn
```

---

## 4. Virtual Portfolio (`/portfolio`)

### Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│  Virtual Portfolio                                                    │
├──────────────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐            │
│  │ ₹10.12L  │  │ +₹12,345 │  │  5.2%    │  │  1.82    │            │
│  │ Total    │  │ Day P&L  │  │ Return   │  │ Sharpe   │            │
│  │ Value    │  │ (+1.23%) │  │ (MTD)    │  │ Ratio    │            │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘            │
│                                                                      │
│  ┌──────────────────────────┬────────────────────────────────────┐   │
│  │  Equity Curve            │  Asset Allocation                   │   │
│  │  [line chart over time]  │  [donut chart + legend]             │   │
│  │                          │  IT: 35% | Finance: 25%             │   │
│  │                          │  Tech: 20% | Pharma: 12% | Cash 8% │   │
│  └──────────────────────────┴────────────────────────────────────┘   │
│                                                                      │
│  Holdings                                                            │
│  ┌──────────────────────────────────────────────────────────────────┐│
│  │ Symbol│ Qty │ Avg Cost │ LTP    │ Value   │ P&L    │ Alloc%   ││
│  │ AAPL  │ 100 │ 173.10   │ 175.42 │ ₹17,542 │ +₹232  │ 17.3%   ││
│  │ MSFT  │  75 │ 375.40   │ 378.90 │ ₹28,418 │ +₹262  │ 28.1%   ││
│  │ TSLA  │  50 │ 243.30   │ 242.10 │ ₹12,105 │  -₹60  │ 12.0%   ││
│  │ Cash  │  —  │    —     │   —    │ ₹8,421  │   —    │  8.3%   ││
│  └──────────────────────────────────────────────────────────────────┘│
└──────────────────────────────────────────────────────────────────────┘
```

### Component Tree

```
PortfolioPage
├── PortfolioHeader
│   └── StatCardRow
│       ├── StatCard (Total Value)
│       ├── StatCard (Day P&L)
│       ├── StatCard (Total Return)
│       └── StatCard (Sharpe Ratio)
│
├── ChartsRow
│   ├── EquityCurveChart (line: portfolio value over time)
│   └── AllocationDonutChart (donut + legend)
│
├── HoldingsTable (DataTable)
│   └── HoldingRow (×n)
│       ├── SymbolCell
│       ├── Quantity (mono)
│       ├── AvgCost (mono)
│       ├── LTP (mono, flash)
│       ├── MarketValue (mono)
│       ├── PnL (ChangeIndicator)
│       ├── AllocationPercent (mini bar)
│       └── ActionButtons (Trade, Chart)
│
└── PortfolioInsights (AI)
    └── AIInsightPanel
        ├── "Portfolio concentrated in IT (52%) — diversification recommended"
        ├── "TSLA position underwater — consider stop-loss at ₹235"
        └── "Strong correlation (0.85) between AAPL & MSFT"
```

---

## 5. Performance Analytics (`/analytics/performance`)

### Component Tree

```
PerformancePage
├── PeriodSelector (1D | 1W | 1M | 3M | 6M | 1Y | All)
│
├── KPIGrid (5-column)
│   ├── StatCard (Total Return %)
│   ├── StatCard (Annualized Return)
│   ├── StatCard (Sharpe Ratio)
│   ├── StatCard (Sortino Ratio)
│   └── StatCard (Maximum Drawdown)
│
├── ChartGrid (2×2)
│   ├── EquityCurveChart (line, with benchmark overlay S&P500)
│   ├── DrawdownChart (filled area, negative values)
│   ├── MonthlyReturnsHeatmap (calendar: green/red cells by month)
│   └── DailyPnLChart (bar chart: profit/loss per day)
│
├── DetailedMetricsTable
│   ├── Return Metrics (CAGR, MTD, YTD, Total)
│   ├── Risk Metrics (StdDev, Volatility, VaR 95, CVaR)
│   ├── Ratio Metrics (Sharpe, Sortino, Calmar, Information, Treynor)
│   ├── Trade Metrics (Win Rate, Avg Win/Loss, Profit Factor, Expectancy)
│   └── Drawdown Metrics (Max DD, Avg DD, DD Duration)
│
└── BenchmarkComparison
    ├── BenchmarkSelector (Nifty50, S&P500, BankNifty)
    └── ComparisonChart (dual-line: portfolio vs benchmark, rebased)
```

---

## 6. Risk Dashboard (`/analytics/risk`)

### Component Tree

```
RiskDashboardPage
├── RiskOverviewCards
│   ├── RiskMeter (semicircle gauge: Low / Medium / High / Critical)
│   ├── VaR95Card ("5% chance of losing > ₹15,000 in a day")
│   ├── MaxPositionExposure
│   └── PortfolioBeta
│
├── ExposureAnalysis
│   ├── SectorExposureChart (horizontal stacked bar)
│   ├── ConcentrationChart (top 5 positions as % of portfolio)
│   └── CorrelationMatrix (heatmap: symbol × symbol)
│
├── StressTestPanel
│   ├── ScenarioCards
│   │   ├── "Market Crash -10%" → projected portfolio loss
│   │   ├── "Sector Rotation" → projected impact
│   │   └── "Interest Rate Hike" → projected impact
│   └── CustomScenarioBuilder
│
├── RiskLimitsConfig
│   ├── MaxPositionSize (slider + input)
│   ├── DailyLossLimit
│   ├── MaxExposurePercent
│   └── MaxCorrelation
│
└── AIRiskInsights
    └── "Portfolio is 52% concentrated in tech — high sector risk"
```

---

## 7. Backtesting (`/backtest`)

### Component Tree

```
BacktestPage
├── BacktestConfigPanel (left side, 360px)
│   ├── StrategySelector (preset strategies dropdown)
│   ├── SymbolSelector (multi-select)
│   ├── DateRangePicker (start, end)
│   ├── InitialCapital Input
│   ├── ParameterInputs (per strategy: period, threshold, etc.)
│   ├── SlippageInput (bps)
│   ├── CommissionInput (bps)
│   └── RunBacktestButton (loading progress bar)
│
├── BacktestResults (main area)
│   ├── ResultsKPIGrid
│   │   ├── TotalReturn
│   │   ├── SharpeRatio
│   │   ├── MaxDrawdown
│   │   ├── WinRate
│   │   └── ProfitFactor
│   │
│   ├── EquityCurveChart (line, with benchmark)
│   ├── DrawdownChart
│   ├── TradeMarkersChart (candlestick + buy/sell markers)
│   │
│   ├── TradesTable (DataTable)
│   │   └── BacktestTradeRow (entry, exit, P&L, duration)
│   │
│   └── MonthlyReturnsTable
│
└── BacktestHistoryList (sidebar or bottom)
    └── BacktestCard (×n)
        ├── StrategyName + Date
        ├── ReturnBadge
        └── ViewDetailsButton
```

---

## 8. Strategy Builder (`/strategy`)

### Component Tree

```
StrategyBuilderPage
├── StrategyToolbar
│   ├── StrategyName Input
│   ├── SaveButton
│   ├── BacktestButton → routes to /backtest with params
│   └── DeployButton (paper mode)
│
├── ConditionBuilder (visual block builder)
│   ├── EntryConditionsSection
│   │   ├── ConditionBlock (×n)
│   │   │   ├── IndicatorSelector ("RSI(14)")
│   │   │   ├── OperatorSelector ("crosses below")
│   │   │   ├── ValueInput ("30")
│   │   │   └── LogicConnector (AND / OR)
│   │   └── AddConditionButton
│   │
│   ├── ExitConditionsSection (same block pattern)
│   │
│   └── RiskManagementSection
│       ├── PositionSizeInput (% of capital)
│       ├── StopLossTypeSelector (Fixed / Trailing / ATR-based)
│       ├── TakeProfitInput
│       └── MaxPositionsInput
│
├── StrategyPreview
│   ├── PseudocodeDisplay (auto-generated from blocks)
│   └── ValidationMessages (errors/warnings)
│
└── SavedStrategiesList
    └── StrategyCard (×n, with edit/delete)
```

---

## 9. AI Model Performance (`/ai/models`)

### Component Tree

```
AIModelPerformancePage
├── ModelOverviewGrid
│   └── ModelCard (×6: LSTM, Transformer, CNN, LightGBM, XGBoost, CatBoost)
│       ├── ModelName + TypeBadge
│       ├── StatusIndicator (Active / Training / Stale)
│       ├── AccuracyDisplay (large %, color-coded)
│       ├── LastTrainedTimestamp
│       ├── SparklineChart (accuracy trend, 30D)
│       └── ActionButtons (Retrain, Details)
│
├── EnsemblePerformanceCard
│   ├── EnsembleAccuracy
│   ├── ModelWeightBars (contribution of each model)
│   └── ConfidenceCalibrationChart
│
├── DetailedMetricsTable
│   ├── Row per model: Accuracy, Precision, Recall, F1, AUC, Sharpe
│   └── Highlighted best-in-class per metric
│
├── TrainingHistoryChart (timeline: model retrains with accuracy markers)
│
└── DriftMonitorPanel
    ├── PredictionDriftChart
    ├── FeatureDriftChart
    └── Alert list (drift warnings)
```

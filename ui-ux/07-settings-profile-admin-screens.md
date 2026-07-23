# TradeMind AI — Settings, Profile, Admin & System Screens

---

## 1. Settings (`/settings`)

### Layout — Sidebar + Content

```
┌──────────────────────────────────────────────────────────────────┐
│  Settings                                                        │
├──────────────┬───────────────────────────────────────────────────┤
│  Categories  │  Setting Content                                  │
│  ┌────────┐  │                                                   │
│  │▸ Theme │  │  Theme & Appearance                               │
│  │ Worksp.│  │  ─────────────────────────                        │
│  │ Notif. │  │  Color Scheme     [Dark ▾]                        │
│  │ Shortc.│  │  Accent Color     [● Blue  ● Cyan  ● Violet]     │
│  │ Data   │  │  Font Size        [──●──] 14px                    │
│  │ Perf.  │  │  Chart Theme      [Dark ▾]                        │
│  │ Trading│  │  Animations        [ON ●]                         │
│  │ AI     │  │  Reduce Motion     [● OFF]                        │
│  │ Cache  │  │  Sidebar Default   [Collapsed ▾]                  │
│  │ Backup │  │                                                   │
│  └────────┘  │  [Save Changes]                                   │
└──────────────┴───────────────────────────────────────────────────┘
```

### Component Tree

```
SettingsPage
├── SettingsSidebar
│   └── SettingsCategoryItem (×10, active highlight)
│
├── SettingsContent (changes per category)
│
├── ThemeSettings
│   ├── ColorSchemeSelect (Dark / Light / System)
│   ├── AccentColorPicker (Blue, Cyan, Violet, Amber, Green)
│   ├── FontSizeSlider (12–18px)
│   ├── ChartThemeSelect
│   ├── AnimationsToggle
│   └── ReduceMotionToggle
│
├── WorkspaceSettings
│   ├── DefaultLayoutSelect (single / dual / quad)
│   ├── SidebarDefaultSelect (collapsed / expanded)
│   ├── DefaultTimeframe (1m / 5m / 1h / 1D)
│   ├── DefaultChartType (Candlestick / OHLC / Line)
│   ├── PanelSizeReset
│   └── RestoreDefaultWorkspace
│
├── NotificationSettings
│   ├── PushNotifications Toggle
│   ├── SoundToggle
│   ├── NotificationTypes (checkboxes)
│   │   ├── Order Fills
│   │   ├── AI Signals
│   │   ├── Price Alerts
│   │   ├── News Alerts
│   │   └── System Updates
│   └── QuietHours (time range)
│
├── KeyboardShortcutSettings
│   ├── ShortcutTable (action + current key + edit)
│   └── ResetToDefault
│
├── DataRefreshSettings
│   ├── MarketDataRefreshRate (1s / 5s / 10s / 30s)
│   ├── PortfolioRefreshRate
│   ├── NewsRefreshRate
│   └── AutoRefreshToggle
│
├── PerformanceSettings
│   ├── ChartMaxBars (500 / 1000 / 2000 / 5000)
│   ├── AnimationQuality (Full / Reduced / None)
│   ├── VirtualizationThreshold
│   └── DataPrefetchToggle
│
├── PaperTradingSettings
│   ├── InitialCapital Input
│   ├── DefaultSlippage (bps)
│   ├── DefaultCommission (bps)
│   ├── MaxPositionSize (% of capital)
│   ├── DailyLossLimit
│   └── ResetAllPositions (danger button)
│
├── AIModelSettings
│   ├── EnabledModels (toggle per model)
│   ├── MinConfidenceThreshold (slider 50–95%)
│   ├── AutoTradeSignals Toggle (future)
│   └── RetrainSchedule display
│
├── CacheSettings
│   ├── CacheSize display
│   ├── ClearChartCache
│   ├── ClearDataCache
│   └── ClearAllCache (danger)
│
└── BackupSettings
    ├── ExportSettings (JSON download)
    ├── ImportSettings (JSON upload)
    ├── ExportWatchlists (CSV)
    └── ExportTradeHistory (CSV)
```

---

## 2. Profile (`/profile`)

### Component Tree

```
ProfilePage
├── ProfileHeader
│   ├── Avatar (large, with upload button)
│   ├── UserName (editable)
│   ├── Email (read-only)
│   ├── RoleBadge (Trader / Admin)
│   └── MemberSince date
│
├── ProfileForm
│   ├── DisplayNameInput
│   ├── TimezoneSelect
│   ├── CurrencySelect (INR / USD / EUR)
│   ├── LanguageSelect
│   └── SaveButton
│
├── SecuritySection
│   ├── ChangePasswordForm
│   │   ├── CurrentPasswordInput
│   │   ├── NewPasswordInput (strength meter)
│   │   ├── ConfirmPasswordInput
│   │   └── UpdateButton
│   ├── TwoFactorAuth Toggle + Setup
│   └── ActiveSessions List (device, IP, last active, revoke)
│
├── APIKeysSection
│   ├── APIKeyTable
│   │   └── APIKeyRow (label, key_preview, permissions, last_used, revoke)
│   └── CreateAPIKeyButton → Modal
│
└── DangerZone
    ├── DeactivateAccountButton
    └── DeleteAccountButton (double confirm)
```

---

## 3. Notifications (`/notifications`)

### Component Tree

```
NotificationsPage
├── NotificationsHeader
│   ├── Title + unread count badge
│   ├── MarkAllReadButton
│   └── FilterTabs (All | Trades | AI Signals | System | News)
│
├── NotificationList (virtualized)
│   └── NotificationItem (×n)
│       ├── TypeIcon (trade / ai / system / news — color-coded)
│       ├── Title ("Order Filled: BUY AAPL × 100")
│       ├── Description ("Filled at ₹175.42 · Total: ₹17,542")
│       ├── Timestamp ("2 minutes ago")
│       ├── UnreadDot (blue circle, if unread)
│       └── ActionButton (View Trade / View Signal / Dismiss)
│
└── EmptyState ("All caught up! No new notifications.")
```

---

## 4. Subscription (`/subscription`)

### Component Tree

```
SubscriptionPage
├── CurrentPlanCard
│   ├── PlanName ("Pro") + StatusBadge (Active)
│   ├── PriceDisplay
│   ├── RenewalDate
│   └── ManageButton
│
├── PlanGrid (3-column)
│   └── PlanCard (×3: Free, Pro, Enterprise)
│       ├── PlanName
│       ├── Price (mono-xl)
│       ├── FeatureList (checkmark items)
│       ├── CurrentPlanBadge (if active)
│       └── UpgradeButton / ContactSalesButton
│
├── UsageSummary
│   ├── APICallsUsed (progress bar)
│   ├── BacktestsRun (progress bar)
│   ├── ModelsAccess
│   └── StorageUsed
│
└── BillingHistory
    └── InvoiceTable (date, amount, status, download link)
```

---

## 5. Logs (`/logs`)

### Component Tree

```
LogsPage
├── LogsToolbar
│   ├── LevelFilter (DEBUG | INFO | WARN | ERROR)
│   ├── ModuleFilter (Market | Trading | AI | System)
│   ├── DateRangePicker
│   ├── SearchInput ("Search log messages...")
│   └── AutoScrollToggle
│
├── LogTable (virtualized, monospace font)
│   └── LogRow (×n)
│       ├── Timestamp (mono, caption-xs)
│       ├── LevelBadge (INFO blue / WARN amber / ERROR red)
│       ├── Module (caption)
│       ├── Message (body-sm, mono)
│       └── ExpandArrow → LogDetail
│
├── LogDetail (expandable row)
│   ├── FullMessage
│   ├── ContextJSON (prettified)
│   ├── RequestID
│   └── StackTrace (if error)
│
└── LogStats (bottom bar)
    ├── TotalEntries
    ├── ErrorCount
    └── LastUpdated
```

---

## 6. Admin Dashboard (`/admin`) — Admin Role Only

### Component Tree

```
AdminDashboardPage
├── AdminHeader
│   └── SystemStatusBadge (Healthy / Degraded / Down)
│
├── SystemMetricsGrid
│   ├── StatCard (Active Users)
│   ├── StatCard (API Requests/min)
│   ├── StatCard (WebSocket Connections)
│   ├── StatCard (CPU Usage %)
│   ├── StatCard (Memory Usage %)
│   └── StatCard (Avg Response Time ms)
│
├── UserManagementSection
│   ├── UserTable (DataTable)
│   │   └── UserRow (name, email, role, last_active, status)
│   └── User actions (edit role, deactivate, delete)
│
├── SystemHealthPanel
│   ├── ServiceStatusTable
│   │   ├── API Server: ✓ Healthy
│   │   ├── WebSocket: ✓ Healthy
│   │   ├── PostgreSQL: ✓ Healthy
│   │   ├── Redis: ✓ Healthy
│   │   ├── Celery Workers: ✓ 2/2 Running
│   │   └── MLflow: ✓ Healthy
│   └── UptimeChart (24h)
│
├── ModelAdminPanel
│   ├── ModelStatusTable (per model: status, last trained, accuracy)
│   ├── ForceRetrainButton (per model)
│   └── TrainingQueueDisplay
│
└── SystemActions
    ├── ClearCacheButton
    ├── PurgeOldDataButton
    ├── MaintenanceModeToggle
    └── ExportSystemReportButton
```

---

## 7. Global Keyboard Shortcuts Reference

| Category | Shortcut | Action |
|---|---|---|
| **Navigation** | `Ctrl+1` | Dashboard |
| | `Ctrl+2` | Charts |
| | `Ctrl+3` | Trading |
| | `Ctrl+4` | Portfolio |
| | `Ctrl+5` | AI Analysis |
| | `Ctrl+K` | Command Palette |
| | `Ctrl+,` | Settings |
| **Charts** | `Space` | Toggle crosshair |
| | `F` | Fullscreen chart |
| | `R` | Replay mode |
| | `1`–`9` | Timeframe quick switch |
| | `Alt+I` | Indicator panel |
| | `Alt+D` | Drawing mode |
| | `Ctrl+Z` | Undo drawing |
| | `+` / `-` | Zoom in/out |
| | `←` / `→` | Pan |
| **Trading** | `Ctrl+B` | Quick buy current symbol |
| | `Ctrl+S` | Quick sell current symbol |
| | `Ctrl+O` | Open order form |
| **General** | `Ctrl+N` | New watchlist |
| | `Ctrl+/` | Toggle sidebar |
| | `Escape` | Close modal/panel |
| | `?` | Show shortcut help |

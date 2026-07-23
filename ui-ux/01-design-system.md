# TradeMind AI — Design System

> Dark-first, glassmorphism-inspired, institutional-grade trading platform aesthetic.

---

## 1. Color Palette

### 1.1 Core Colors (CSS Custom Properties / Tailwind Tokens)

| Token | Hex | HSL | Usage |
|---|---|---|---|
| `--bg-primary` | `#0A0E17` | 220 30% 6% | App background |
| `--bg-secondary` | `#111827` | 217 33% 11% | Card / panel background |
| `--bg-tertiary` | `#1A2235` | 218 33% 15% | Elevated surfaces |
| `--bg-hover` | `#1E293B` | 217 33% 17% | Hover states |
| `--bg-active` | `#243044` | 215 32% 20% | Active / pressed |
| `--bg-glass` | `rgba(17,24,39,0.72)` | — | Glassmorphism panels |
| `--border-primary` | `rgba(255,255,255,0.06)` | — | Default borders |
| `--border-hover` | `rgba(255,255,255,0.12)` | — | Hover borders |
| `--border-focus` | `#3B82F6` | 217 91% 60% | Focus rings |

### 1.2 Text Colors

| Token | Hex | Usage |
|---|---|---|
| `--text-primary` | `#F1F5F9` | Primary text |
| `--text-secondary` | `#94A3B8` | Secondary / muted |
| `--text-tertiary` | `#64748B` | Disabled / hints |
| `--text-inverse` | `#0A0E17` | On light backgrounds |

### 1.3 Accent Colors

| Token | Hex | Usage |
|---|---|---|
| `--accent-blue` | `#3B82F6` | Primary actions, links, focus |
| `--accent-blue-hover` | `#2563EB` | Blue hover state |
| `--accent-cyan` | `#06B6D4` | AI indicators, data highlights |
| `--accent-violet` | `#8B5CF6` | AI confidence, premium features |
| `--accent-amber` | `#F59E0B` | Warnings, pending states |

### 1.4 Semantic Colors

| Token | Hex | Usage |
|---|---|---|
| `--green` | `#10B981` | Profit, buy, bullish, success |
| `--green-muted` | `rgba(16,185,129,0.15)` | Green badge backgrounds |
| `--red` | `#EF4444` | Loss, sell, bearish, error |
| `--red-muted` | `rgba(239,68,68,0.15)` | Red badge backgrounds |
| `--yellow` | `#F59E0B` | Warning, caution |
| `--yellow-muted` | `rgba(245,158,11,0.15)` | Warning badge backgrounds |

### 1.5 Chart Colors

| Token | Hex | Usage |
|---|---|---|
| `--chart-candle-up` | `#10B981` | Bullish candle body |
| `--chart-candle-down` | `#EF4444` | Bearish candle body |
| `--chart-wick-up` | `#34D399` | Bullish candle wick |
| `--chart-wick-down` | `#F87171` | Bearish candle wick |
| `--chart-volume-up` | `rgba(16,185,129,0.3)` | Volume bars (up) |
| `--chart-volume-down` | `rgba(239,68,68,0.3)` | Volume bars (down) |
| `--chart-grid` | `rgba(255,255,255,0.04)` | Chart grid lines |
| `--chart-crosshair` | `rgba(255,255,255,0.3)` | Crosshair lines |
| `--chart-sma-20` | `#3B82F6` | SMA 20 line |
| `--chart-sma-50` | `#F59E0B` | SMA 50 line |
| `--chart-sma-200` | `#EF4444` | SMA 200 line |
| `--chart-bb` | `rgba(139,92,246,0.4)` | Bollinger Bands fill |

---

## 2. Typography System

### 2.1 Font Stack

```
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-mono: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace;
--font-display: 'Inter', sans-serif;   /* weight 600-800 for headings */
```

Google Fonts import: `Inter:wght@300;400;500;600;700;800` + `JetBrains Mono:wght@400;500;600`

### 2.2 Type Scale

| Token | Size | Weight | Line Height | Letter Spacing | Usage |
|---|---|---|---|---|---|
| `display-xl` | 36px | 800 | 1.1 | -0.02em | Hero / landing numbers |
| `display` | 28px | 700 | 1.2 | -0.02em | Page titles |
| `heading-lg` | 22px | 700 | 1.3 | -0.01em | Section headers |
| `heading` | 18px | 600 | 1.3 | -0.01em | Card titles |
| `heading-sm` | 15px | 600 | 1.4 | 0 | Sub-headers |
| `body` | 14px | 400 | 1.5 | 0 | Default text |
| `body-sm` | 13px | 400 | 1.5 | 0.01em | Secondary text |
| `caption` | 12px | 500 | 1.4 | 0.02em | Labels, metadata |
| `caption-xs` | 11px | 500 | 1.3 | 0.03em | Badges, tiny labels |
| `mono` | 13px | 500 | 1.4 | 0.05em | Prices, numbers, code |
| `mono-lg` | 18px | 600 | 1.2 | 0.02em | Large price displays |
| `mono-xl` | 28px | 700 | 1.1 | 0 | Portfolio value |

### 2.3 Typography Rules

- All financial numbers use `font-mono` — prices, volumes, percentages, P&L
- Section headers use `font-display` with `font-weight: 600+`
- Body text uses `font-primary` at `400`
- Tabular numbers: `font-variant-numeric: tabular-nums` on all numeric columns
- No text smaller than 11px anywhere in the application

---

## 3. Spacing System

### 3.1 Base Unit: 4px

| Token | Value | Usage |
|---|---|---|
| `space-0.5` | 2px | Micro gaps (icon–text paired) |
| `space-1` | 4px | Tight padding (badges) |
| `space-1.5` | 6px | Compact list items |
| `space-2` | 8px | Inner element padding |
| `space-3` | 12px | Card inner padding |
| `space-4` | 16px | Standard padding / gaps |
| `space-5` | 20px | Section padding |
| `space-6` | 24px | Card padding, panel gaps |
| `space-8` | 32px | Major section separation |
| `space-10` | 40px | Page-level margins |
| `space-12` | 48px | Top bar height |
| `space-16` | 64px | Sidebar width (collapsed) |

### 3.2 Component Dimensions

| Element | Dimension |
|---|---|
| Top navigation bar | 48px height |
| Left sidebar (collapsed) | 64px width |
| Left sidebar (expanded) | 240px width |
| Panel minimum width | 320px |
| Panel minimum height | 200px |
| Button height (default) | 36px |
| Button height (small) | 28px |
| Button height (large) | 44px |
| Input height | 36px |
| Table row height | 40px |
| Tab bar height | 40px |
| Status bar height | 28px |

---

## 4. Glassmorphism & Visual Effects

### 4.1 Glass Panel

```css
.glass-panel {
  background: rgba(17, 24, 39, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  backdrop-filter: blur(16px) saturate(1.2);
  -webkit-backdrop-filter: blur(16px) saturate(1.2);
}
```

### 4.2 Elevation Levels

| Level | Box Shadow | Usage |
|---|---|---|
| Flat | none | Inline elements, text |
| Raised | `0 1px 3px rgba(0,0,0,0.3)` | Cards, table rows |
| Floating | `0 4px 16px rgba(0,0,0,0.4)` | Dropdown menus, popovers |
| Modal | `0 8px 32px rgba(0,0,0,0.5)` | Modals, command palette |
| Overlay | `0 16px 48px rgba(0,0,0,0.6)` | Floating widgets, context menus |

### 4.3 Border Radius Scale

| Token | Value | Usage |
|---|---|---|
| `radius-sm` | 4px | Badges, small elements |
| `radius-md` | 8px | Buttons, inputs, table cells |
| `radius-lg` | 12px | Cards, panels |
| `radius-xl` | 16px | Modals, large containers |
| `radius-full` | 999px | Avatars, pills, toggles |

---

## 5. Animation Specifications (Framer Motion)

### 5.1 Timing Curves

| Curve | CSS / Framer | Usage |
|---|---|---|
| `ease-default` | `[0.25, 0.1, 0.25, 1.0]` | General transitions |
| `ease-in-out` | `[0.4, 0, 0.2, 1]` | Page transitions |
| `ease-out` | `[0, 0, 0.2, 1]` | Enter animations |
| `ease-in` | `[0.4, 0, 1, 1]` | Exit animations |
| `spring-snappy` | `{ stiffness: 300, damping: 25 }` | Toggles, switches |
| `spring-bouncy` | `{ stiffness: 200, damping: 15 }` | Notifications, toasts |

### 5.2 Animation Durations

| Duration | Value | Usage |
|---|---|---|
| `instant` | 100ms | Hover color changes |
| `fast` | 150ms | Button press, toggle |
| `normal` | 250ms | Panel expand/collapse |
| `smooth` | 350ms | Page transitions |
| `slow` | 500ms | Modal open/close |

### 5.3 Specific Animations

| Element | Animation | Specification |
|---|---|---|
| **Page Transition** | Fade + slide-up | `opacity: 0→1, y: 8→0, 350ms ease-in-out` |
| **Panel Resize** | Width/height tween | `layout: true, 250ms ease-default` |
| **Sidebar Toggle** | Width collapse | `width: 240→64px, 250ms ease-in-out` |
| **Card Hover** | Lift + border glow | `y: -2px, border-color: white/12%, 150ms` |
| **Price Tick (Up)** | Flash green | `bg: green-muted → transparent, 800ms` |
| **Price Tick (Down)** | Flash red | `bg: red-muted → transparent, 800ms` |
| **Notification** | Slide-in from right | `x: 100→0, opacity: 0→1, spring-bouncy` |
| **Modal** | Scale + fade | `scale: 0.95→1, opacity: 0→1, 300ms` |
| **Skeleton Loader** | Shimmer pulse | `bg-gradient sweep, 1.5s infinite` |
| **Data Refresh** | Subtle pulse | `opacity: 1→0.6→1, 400ms` |
| **Dropdown Open** | Scale-Y from top | `scaleY: 0→1, origin-top, 200ms ease-out` |
| **Tab Switch** | Underline slide | `layoutId animated indicator, spring-snappy` |

---

## 6. Accessibility Rules

| Rule | Implementation |
|---|---|
| **Contrast** | Minimum 4.5:1 for body text, 3:1 for large text (WCAG AA) |
| **Focus Visible** | 2px `--accent-blue` ring offset 2px on all interactive elements |
| **Keyboard Nav** | Full keyboard navigation: Tab, Shift+Tab, Enter, Escape, Arrow keys |
| **ARIA Labels** | All icons-only buttons have `aria-label`; charts have `aria-description` |
| **Screen Reader** | Live regions for price updates, notifications, trade confirmations |
| **Reduced Motion** | Respect `prefers-reduced-motion`: disable all non-essential animations |
| **Color Blind** | Never rely on color alone — use icons + labels alongside green/red |
| **Font Scaling** | Supports browser zoom up to 200% without layout breaking |

---

## 7. Responsive Breakpoints

| Breakpoint | Width | Layout Adaptation |
|---|---|---|
| `desktop-sm` | 1280px – 1439px | Sidebar collapsed by default, single chart |
| `desktop` | 1440px – 1919px | Sidebar expanded, standard panels |
| `desktop-lg` | 1920px – 2559px | Multi-chart, wider panels |
| `ultrawide` | 2560px+ | 3+ chart grid, expanded data tables |
| `4k` | 3840px+ | Maximum information density, 4-chart grid |

### Panel Resizing Rules

- Panels use CSS Grid + `react-resizable-panels` for drag-to-resize
- Minimum panel width: 320px, minimum height: 200px
- Double-click divider → reset to default split
- Panel state persisted to localStorage
- Multi-monitor support: each window independently scrollable

---

## 8. Loading, Error, Empty, Success States

### 8.1 Loading States

| Context | Pattern |
|---|---|
| **Page Load** | Full skeleton screen matching page layout (shimmer pulse) |
| **Data Table** | Row skeletons (5 rows) with column-width matching |
| **Chart** | Centered spinner + "Loading market data…" within chart area |
| **Inline Data** | Skeleton pill replacing numerical value |
| **Background** | Toast: "Refreshing data…" with progress bar |
| **AI Inference** | Pulsing brain icon + "AI analyzing…" with estimated time |

### 8.2 Error States

| Context | Pattern |
|---|---|
| **API Error** | Red toast (top-right): icon + message + retry button |
| **Chart Error** | Inline: `AlertTriangle` icon + "Failed to load chart data" + Retry |
| **WebSocket Lost** | Status bar turns amber: "Connection lost · Reconnecting…" |
| **Auth Expired** | Modal: "Session expired" → redirect to login |
| **Validation** | Inline field error below input, red border |

### 8.3 Empty States

| Context | Pattern |
|---|---|
| **No Watchlist** | Illustration + "Create your first watchlist" + CTA button |
| **No Trades** | Illustration + "No trades yet" + "Place your first paper trade" |
| **No Signals** | Illustration + "AI is warming up" + "Signals will appear here" |
| **No Notifications** | Illustration + "All caught up!" |
| **Search No Results** | "No results for '{query}'" + suggestions |

### 8.4 Success States

| Context | Pattern |
|---|---|
| **Order Placed** | Green toast: "Order placed successfully · AAPL BUY 100" |
| **Backtest Complete** | Toast + badge on sidebar: "Backtest finished · View results" |
| **Model Trained** | Notification: "AI model retrained · Accuracy: 62.3%" |
| **Settings Saved** | Inline checkmark animation replacing save button |

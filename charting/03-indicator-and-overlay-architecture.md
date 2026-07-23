# Chart Workspace — Indicator & Overlay Architecture

> Extensible indicator plugin registration models, candlestick patterns, AI analytics, and paper trading visualizations.

---

## 1. Indicator Plug-in Architecture

To support hot-swapping and third-party extensions, the charting workspace decouples indicators into a modular **Plugin Engine**. Registering a new indicator requires conforming to the standard indicator interface.

```
       ┌────────────────────────────────────────────────────────┐
       │                 IndicatorRegistry                      │
       └────────────────────────┬───────────────────────────────┘
                                │ Registers
                  ┌─────────────┼─────────────┐
                  ▼             ▼             ▼
             ┌─────────┐   ┌─────────┐   ┌─────────┐
             │SMA      │   │RSI      │   │Custom   │
             │Indicator│   │Indicator│   │Indicator│
             └─────────┘   └─────────┘   └─────────┘
```

### Indicator Interface Definition
Every indicator implements the following class interface:

```typescript
interface IndicatorPlugin<TParams = Record<string, any>> {
  id: string;               // e.g. "rsi_14"
  name: string;             // Display name (e.g. "Relative Strength Index")
  shortName: string;        // Legend label (e.g. "RSI")
  parameters: TParams;      // Default parameters configuration
  pane: 'main' | 'sub';     // Render directly on price panel vs separate panel
  
  // Computes indicator output series array from normalized candle arrays
  compute(ohlcv: OhlcBar[]): Array<Record<string, number>>;
  
  // Custom canvas rendering directives (for overlays like Bollinger Bands / VWAP)
  render(ctx: CanvasRenderingContext2D, data: Record<string, any>): void;
}
```

### Supported Indicators (Initial Set)
1. **Overlay Indicators (Price Pane)**: SMA, EMA, VWAP, Bollinger Bands, SuperTrend, Pivot Points, Volume Profile.
2. **Sub-pane Indicators (Separate Panel)**: RSI, MACD, Stochastic RSI, ADX, ATR, OBV, MFI, CCI.

*New indicators are compiled and dynamically loaded into the workspace by registering their modules to the global `IndicatorRegistry` without modifying the core chart renderer.*

---

## 2. Pattern Overlay Layer (`PatternOverlayLayer`)

Renders machine-learning detected pattern markers directly on top of the active price chart series using canvas indicators:

```
    Double Top Marker (Resistance zone target)
           ▼
        ┌──▼──┐     [Confidence: 94%]
        │ M   │     [Age: 12 bars]
        └──┬──┘     [Hist Success: 72%]
    ○      │      ○ (Peaks)
   / \    / \    / \
  /   \  /   \  /   \
 /     \/     \/     \
/                     \ (Price bar)
```

- **Interactive Hover Cards**: Clicking a pattern marker displays an overlay detail modal detailing:
  - **Detection Confidence**: e.g., `85%`.
  - **Age**: Time elapsed since pattern compilation (in elapsed bars).
  - **Historical Success Rate**: Percentage of similar setups that hit profit targets over the last 100 iterations.
  - **AI Explanation**: Short natural-language prompt describing the technical pattern implication (e.g. *"The Double Top indicates strong resistance at 19,890. Volume decreased on the second peak, signaling buyers are losing momentum."*).

---

## 3. AI Overlay Layer (`AIOverlayLayer`)

Maps predictions, features, and model metrics from the AI engine onto the visual timeline.

```
       [ Resistance Band ]  ───── Price: 19,880 - 19,900 (Stiff Volatility)
                                                            
 ====► [ Liquidity Pool ]   ───── Volume Cluster (Buy liquidity support)
                                                            
       [ Economical Event ] ───── GDP Release Marker (News Sentiment Impact)
```

- **Support & Resistance (S/R) Zones**: Renders horizontal shading bands. High-strength zones are colored green (Support) and red (Resistance), with line opacity proportional to historical test frequency.
- **Liquidity Pools**: Highlight areas of high market volume concentrations (order pools). Measured using the TimescaleDB-calculated volume profiles.
- **Economic Event / News Markers**: Placed on the time x-axis base. Hovering over a marker pulls sentiment indicators (score, label, impact severity) from the News database schema.
- **Historical Analogs**: Provides matches of historically similar setups, allowing traders to overlay historical paths over current price trends.

---

## 4. Paper Trading Overlay Layer (`TradeOverlayLayer`)

Draws active paper orders, positions, and targets, allowing traders to adjust parameters directly on the chart:

```
  [ Take Profit Target ] ────── [X] TP Limit: 19,950 ─────── PnL: +$1,200 (Green)
                                 (Drag anchor to edit price)
  
  [ Entry Price ] ───────────── [ ] Long Position: 19,830 ── Qty: 100 Contracts
  
  [ Stop Loss Target ] ──────── [X] SL Stop: 19,780 ──────── PnL: -$500 (Red)
```

- **Drag-to-Modify Controls**: Dragging the Stop Loss or Take Profit line updates the order bounds inside `trading.paper_orders` in real time.
- **Timeline Progression**: Highlights entries and exits with connecting dashed arrows, mapping transaction progression.

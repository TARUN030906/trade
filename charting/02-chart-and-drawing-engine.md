# Chart Workspace — Chart & Drawing Engine

> High-performance chart rendering wrappers, customization configurations, drawing tools, and vector coordinate management.

---

## 1. Chart Rendering Wrapper Architecture

To achieve 60 FPS performance without writing a custom canvas webgl renderer from scratch, the system wraps TradingView's **Lightweight Charts API** (or financial graphing equivalent). The wrapper interface separates the direct charting engine from the React/Vue components.

```
       ┌──────────────────────────────────────────────┐
       │             ChartWindow Wrapper              │
       └──────────────────────┬───────────────────────┘
                              │ instantiates
                              ▼
       ┌──────────────────────────────────────────────┐
       │          LightweightCharts Instance          │
       │     (Canvas-based core charting library)      │
       └────┬────────────┬─────────────┬───────────┬──┘
            │            │             │           │
            ▼            ▼             ▼           ▼
       ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
       │Candle    │ │Volume    │ │Line      │ │Overlay   │
       │Series    │ │Series    │ │Series    │ │Panels    │
       └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

### Chart Type Conversions
- **Standard (Candlestick, OHLC, Line, Area)**: Mapped directly to core series type drivers.
- **Volume**: Placed inside a separate sub-chart pane (Pane 1) aligned underneath the primary price pane (Pane 0), sharing the same time axis.
- **Heikin Ashi**: Ticks are normalized as Heikin Ashi bars prior to charting updates:
  - $Close_{HA} = \frac{Open + High + Low + Close}{4}$
  - $Open_{HA} = \frac{Open_{HA\_Prev} + Close_{HA\_Prev}}{2}$
  - $High_{HA} = \max(High, Open_{HA}, Close_{HA})$
  - $Low_{HA} = \min(Low, Open_{HA}, Close_{HA})$
- **Renko**: Synthesized bar blocks (bricks) of fixed size (pip ranges) computed in memory. The charting engine displays these brick sequences as custom bar sets.
- **Tick Charts**: Reconstructed chart series where new candles are drawn based on transaction tick count (e.g. 50 ticks, 100 ticks) instead of time-based intervals.

---

## 2. Drawing Subsystem Architecture

Drawing tools are represented as vector vectors plotted over pixel coordinate planes. An overlay canvas is stacked directly on top of the charting engine frame to intercept user cursor clicks.

```
┌─────────────────────────────────────────────────────────────────┐
│ Overlay Vector Drawing Canvas (PointerEvent Listener)            │
│  - Captures Cursor interactions (down, move, up)                │
│  - Computes coordinates mapping: (Pixel-X, Y) ──► (Time, Price) │
├─────────────────────────────────────────────────────────────────┤
│ Core Chart Rendering Canvas (TradingView Lightweight Charts)     │
│  - Renders price grids and indicators                           │
└─────────────────────────────────────────────────────────────────┘
```

### Vector Node Data Contracts
Every drawing is an instance of a base vector schema:

```typescript
interface VectorDrawing {
  id: string;               // Unique UUID v4
  type: 'trendline' | 'fib_retracement' | 'rr_tool' | 'channel' | 'rect';
  points: Array<{ time: number; price: number }>; // Anchor coordinates
  properties: {
    color: string;
    width: number;
    style: 'solid' | 'dashed' | 'dotted';
    fillColor?: string;
    locked: boolean;
    visible: boolean;
  };
  isActive: boolean;
}
```

- **Fibonacci Retracement**: Computes horizontal bands based on 2 anchor coordinates $(t_1, p_1)$ and $(t_2, p_2)$ at coefficients: `0.0`, `0.236`, `0.382`, `0.5`, `0.618`, `0.786`, `1.0`.
- **Long/Short Risk Reward Tool**: Three coordinates defining:
  1. Entry price ($p_{entry}$)
  2. Profit target ($p_{target}$)
  3. Stop loss ($p_{stop}$)
  - Outputs structural PnL risk math: $Multiplier = \frac{|p_{target} - p_{entry}|}{|p_{entry} - p_{stop}|}$. Visualizes colored profit zones (green) and loss risk areas (red).

---

## 3. Drawing State Machine & Undo/Redo Engine

The `DrawingStateManager` handles canvas events and tracks operations in history registers to support multi-step undo/redo:

```
[ Canvas interaction ] ──► Action (add/edit/delete)
                                │
                                ▼
                       [ History Manager ]
                        ├─► Undo Stack (Max: 50 states)
                        └─► Redo Stack (Cleared on new action)
```

```typescript
class HistoryManager {
  private undoStack: Array<VectorDrawing[]> = [];
  private redoStack: Array<VectorDrawing[]> = [];
  private activeState: VectorDrawing[] = [];

  public pushState(newState: VectorDrawing[]): void {
    if (this.undoStack.length >= 50) {
      this.undoStack.shift(); // Evict oldest history state
    }
    this.undoStack.push(JSON.parse(JSON.stringify(this.activeState)));
    this.activeState = JSON.parse(JSON.stringify(newState));
    this.redoStack = []; // Reset redo pointer
  }

  public undo(): VectorDrawing[] | null {
    if (this.undoStack.length === 0) return null;
    const previous = this.undoStack.pop()!;
    this.redoStack.push(JSON.parse(JSON.stringify(this.activeState)));
    this.activeState = previous;
    return this.activeState;
  }

  public redo(): VectorDrawing[] | null {
    if (this.redoStack.length === 0) return null;
    const next = this.redoStack.pop()!;
    this.undoStack.push(JSON.parse(JSON.stringify(this.activeState)));
    this.activeState = next;
    return this.activeState;
  }
}
```

### Edit Operations & Locking
- **Locking**: If `drawing.properties.locked = true`, pointer events bypass this vector's drag nodes, preventing accidental coordinate shifts during drag operations.
- **Templates**: Users can save line/font color profiles (e.g. "Liquidity Zone Green", "Daily Key Levels") to speed up chart annotations.
- **Cleanups**: High-performance multi-delete via selection box searches bounds (overlapping rectangle intersects drawing arrays).

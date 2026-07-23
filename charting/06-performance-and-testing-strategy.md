# Chart Workspace — Performance & Testing

> Low-latency rendering pipelines, requestAnimationFrame throttling, unit test assertions, and horizontal scaling strategies.

---

## 1. 60 FPS Rendering Performance

Financial charting workspaces encounter severe UI slowdowns when rendering dozens of indicators alongside thousands of tick ticks. The workspace implements rendering optimizations at the browser engine level to guarantee 60 FPS output.

```
       [ Live WebSocket Tick Update ]
                     │
                     ▼
         [ State Mutation (Redux) ]
                     │
                     ▼
         [ RequestAnimationFrame ]  ──► Throttles draw loops to match 60Hz rate
                     │
                     ▼
    ┌────────────────┬────────────────┐
    ▼                                 ▼
[ Offscreen Canvas ]          [ Layers Stack ]
- Draws static grids/axes       - Dynamic vectors: Crosshairs & Drawings
- Cached as bitmap images       - Redrawn independently on pointer move
```

### 1.1 Render Layer Partitioning
- **Static Canvas**: Gridlines, background ticks, and x/y axis labels are rendered to an **Offscreen Canvas** once and cached as a static bitmap image. This layer is only redrawn during active zoom/pan operations.
- **Dynamic Price Series Canvas**: Price bars (Candlesticks/Line) are drawn on the primary layer.
- **Vector Annotation Canvas**: Drawing objects and cursors are separated onto a dynamic topmost overlay canvas. Moving the crosshair only redrains the lightweight cursor coordinates, leaving the price candle blocks unchanged.

### 1.2 Update Throttling via RequestAnimationFrame
- The system prevents redundant redraw loops. Ticks arriving at 50ms intervals are cached in a temporary memory buffer.
- Redrawing occurs exclusively inside `window.requestAnimationFrame()` calls, spacing rendering intervals to match the screen's vertical refresh speed (60Hz or 120Hz).
  ```javascript
  // Batch render scheduler pattern
  let renderRequestPending = false;
  
  function queueChartRedraw() {
    if (renderRequestPending) return;
    renderRequestPending = true;
    
    window.requestAnimationFrame(() => {
      renderAllChartLayers();
      renderRequestPending = false;
    });
  }
  ```

---

## 2. Dynamic Data Pruning (Smooth Zoom & Pan)

As traders scroll backward through historical data, fetching millions of bars will freeze browser thread memory.
- **Dynamic Viewport Pruning**: The chart component only renders bars currently visible within the coordinate boundaries. If the chart width is 500 pixels, it restricts rendering loops to the corresponding 500 bar data offset, ignoring out-of-view datasets.
- **On-Demand Pagination**: Scrolling to the left boundary of a chart triggers a silent background REST query to the database (`GET /api/v1/market/candles?offset=X`) to load the next 1000 history bars, appending them seamlessly into the active array.

---

## 3. Testing Strategy

### 3.1 Unit Testing Scenarios (Jest / Playwright)
- **Math Verification**: Run mock bar arrays through the `IndicatorRegistry` paths (e.g. SMA/RSI calculators) and test calculated coordinate positions against expected outputs.
- **History Rollback Checks**: Verify that drawing an annotation, performing `HistoryManager.undo()`, and verifying state registers matches pre-action drawing list states.
- **Grid Sync Verification**: Connect a virtual crosshair cursor to Chart A and mock a mouse coordinate drift; verify that linked target Chart B is executing matching focus changes.

### 3.2 Automated Latency Regression (Smoke Tests)
- Mock a high-speed tick input stream (120,000 ticks/minute) and verify that browser thread memory usage remains constant (no memory leaks) and execution frames remain steady at $\ge 55$ FPS.

---

## 4. Future Scalability Strategy

- **Offscreen Canvas Workers**: Move heavy indicator calculations and canvas drawing generation logic off the main browser UI thread into background **Web Workers** using `OffscreenCanvas`. This allows the rendering thread to run concurrently with high-speed websocket ticks, completely preventing UI freezing or dropped frames.
- **WebAssembly Math Modules**: Port heavy pattern scanning calculations (e.g. structural Fibonacci cluster overlaps) into Rust/C++ compiled as WebAssembly (Wasm) modules, obtaining native processing speeds in the browser.

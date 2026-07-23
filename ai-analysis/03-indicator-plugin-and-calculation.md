# AI Technical Analysis Engine — Indicator Plugin & Pipeline

> Extensible indicator plugin registration models, dynamic calculations, and multi-timeframe pipelined calculation runs.

---

## 1. Indicator Plugin Interface Definition

The engine calculates technical indicators through a modular **Plugin Interface**. Indicators are defined as self-contained modules registerable to the calculation runtime. This ensures new indicators can be added without modifying the core pipeline loop.

```python
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any

class BaseIndicator(ABC):
    """
    Abstract Base Class for all AI Indicator Plugins.
    """
    @property
    @abstractmethod
    def indicator_id(self) -> str:
        """Unique indicator string (e.g. 'rsi', 'macd')"""
        pass

    @abstractmethod
    def calculate(self, df: pd.DataFrame, params: Dict[str, Any]) -> pd.DataFrame:
        """
        Takes a Pandas DataFrame with OHLCV data and updates it with 
        indicator calculation columns.
        """
        pass
```

### Concrete Plugin Example: SuperTrend

```python
class SuperTrendIndicator(BaseIndicator):
    @property
    def indicator_id(self) -> str:
        return "supertrend"

    def calculate(self, df: pd.DataFrame, params: Dict[str, Any]) -> pd.DataFrame:
        period = params.get("period", 10)
        multiplier = params.get("multiplier", 3.0)
        
        # Calculate ATR
        hl = df["high"] - df["low"]
        hc = (df["high"] - df["close"].shift(1)).abs()
        lc = (df["low"] - df["close"].shift(1)).abs()
        tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()

        # Compute basic upper and lower bands
        hl2 = (df["high"] + df["low"]) / 2
        basic_ub = hl2 + (multiplier * atr)
        basic_lb = hl2 - (multiplier * atr)
        
        # Generate final SuperTrend direction lines (in-memory vectorized loop)
        # Vectorized calculations append 'supertrend_line' and 'supertrend_dir' (1 for Bull, -1 for Bear)
        # ...
        return df_with_indicator_columns
```

---

## 2. Ingest & Processing Pipeline

Indicator workflows run on an asynchronous, event-driven timeline.

```
       [ Live Bar / Tick Event ]
                   │
                   ▼
       [ Ingestion Queue Router ]
                   │ (Pipes to worker pool)
                   ▼
┌──────────────────────────────────────────────┐
│  Instrument Timeframe Worker (Async Task)    │
│  - Fetches last N historical bars            │
│  - Executes active Indicator plugins         │
│  - Emits modified DataFrame to Analyzers     │
└──────────────────┬───────────────────────────┘
                   │
       ┌───────────┼───────────┐
       ▼           ▼           ▼
   [ Trend ]  [ Momentum ] [ Structure ] ... (6 Micro-Analyzers)
```

### Calculation Steps
1. **Instrument Broker**: Multi-threaded handlers listen to Redis Pub/Sub channels (e.g., `ohlcv:1m:*`).
2. **History Hydration**: On a new bar close, the worker retrieves the last $K$ historical bars (e.g., $K=300$ for indicator lookbacks).
3. **Indicator Pipeline Runs**: The worker feeds the historical bars into python libraries (e.g., `pandas-ta` wrappers) matching registered indicators.
4. **Analyzer Scattering**: The indicator-rich outputs are passed concurrently to the 6 micro-analyzers to extract structural price marks.

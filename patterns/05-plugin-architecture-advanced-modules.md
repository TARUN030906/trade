# Pattern Recognition Engine — Plugin Extensions

> Extensible plugin architecture templates for Harmonics, Wyckoff Accumulation, Elliott Wave, and Market Profile integrations.

---

## 1. Advanced Plugin Registration Engine

To ensure that the core pattern workspace can support advanced technical models without core code refactoring, the engine implements a **Plugin Architecture**. Advanced modules inherit from a standardized base interface.

```
                  ┌──────────────────────────────┐
                  │       PatternPluginRegistry  │
                  └──────────────┬───────────────┘
                                 │ Dynamically Loads
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│HarmonicPlugin    │    │ElliottWavePlugin │    │WyckoffPlugin     │
│(Butterfly, Bat)  │    │(1-5 Impulse, ABC)│    │(Phases A-E, ST)  │
└──────────────────┘    └──────────────────┘    └──────────────────┘
```

### Modular Class Interface Contract

```python
from abc import ABC, abstractmethod
import pandas as pd
from typing import List, Dict, Any

class BasePatternPlugin(ABC):
    """
    Abstract Interface for Advanced Pattern Plugins.
    """
    @property
    @abstractmethod
    def plugin_name(self) -> str:
        """Name identification of the plugin (e.g. 'harmonics')"""
        pass

    @abstractmethod
    def scan(self, df_ohlcv: pd.DataFrame, parameters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Executes shape matching on the provided DataFrame.
        Returns a list of candidate pattern dictionaries.
        """
        pass
```

---

## 2. Optional Advanced Modules (Technical Rules)

### 2.1 Harmonic Pattern Plugin (`HarmonicPlugin`)
- **Mathematical Formations**: Detects Gartley, Butterfly, Bat, and Crab structures.
- **Ratios verification**: Checks Fibonacci convergence ratio parameters across 5 swing points ($X, A, B, C, D$):
  - **Gartley Ideal**: $B$ retracement at $0.618$ of $XA$; $C$ retracement at $0.382$ to $0.886$ of $AB$; $D$ completion at $0.786$ of $XA$.
  - **Butterfly Ideal**: $B$ at $0.786$ of $XA$; $C$ at $0.382$ to $0.886$ of $AB$; $D$ completion extension at $1.272$ or $1.618$ of $XA$.

### 2.2 Elliott Wave Plugin (`ElliottWavePlugin`)
- **Formations**: Computes 5-wave motive impulses followed by 3-wave corrective formations ($A, B, C$).
- **Rules Verification**:
  1. Wave 2 must not retrace more than 100% of Wave 1.
  2. Wave 3 is never the shortest of the motive waves (evaluate length: $Wave\_3 > Wave\_1$ or $Wave\_3 > Wave\_5$).
  3. Wave 4 must not enter the price territory of Wave 1.

### 2.3 Wyckoff Structure Plugin (`WyckoffPlugin`)
- **Structure**: Scans accumulation range consolidations across 5 phases ($A$ to $E$):
  - **Phase A**: Prelim Support ($PS$), Selling Climax ($SC$), Automatic Rally ($AR$), Secondary Test ($ST$).
  - **Phase C**: Spring (false breakdown of range low that traps shorts before resuming upwards).
  - **Phase D**: Sign of Strength ($SOS$), Last Point of Support ($LPS$), leading to breakout Phase E.

### 2.4 Market Profile Plugin (`MarketProfilePlugin`)
- Tracks Value Area ($VA$), Value Area High/Low ($VAH, VAL$), Point of Control ($POC$, highest volume price level), and Single Prints from raw transaction records.

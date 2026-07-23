# Strategy Builder & Execution Framework — Block Marketplace & Plugins

> Extensible plugin APIs, block registering hooks, and math operators extensions layouts.

---

## 1. Block Marketplace Architecture & Extensibility

To allow developers to extend capabilities without modifying the core engine, the platform implements a **Plugin API** and registry. This architecture enables third-party integration of custom indicators, mathematical models, risk evaluation criteria, and external sentiment engines.

```
 [ Built-in Blocks ]     [ Custom Extensions / Registered Packages ]
        │                                  │
        ▼                                  ▼
 ┌─────────────┐                    ┌─────────────┐
 │ Core Engine │◄───────────────────┤ Plugin API  │
 └─────────────┘                    └─────────────┘
                                           ▲
                                           │ Instantiates
                                    ┌──────┴──────┐
                                    │ Custom Block│
                                    └─────────────┘
```

---

## 2. Plugin API Interface Specification

Every marketplace block plugin class must inherit from `BaseNodePlugin` and register its signature using decorators:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseNodePlugin(ABC):
    """
    Interface for third-party marketplace block plugins.
    """
    @property
    @abstractmethod
    def block_metadata(self) -> Dict[str, Any]:
        """
        Returns block catalog parameters (category, parameters types, connections slots).
        """
        pass

    @abstractmethod
    def validate_parameters(self, params: Dict[str, Any]) -> bool:
        """
        Validates the parameter types and values configured in the UI.
        """
        pass

    @abstractmethod
    def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes the block logic during a strategy run.
        """
        pass
```

---

## 3. Supported Marketplace Block Types

1. **Custom Indicators**: Custom calculations or specialized scripts (e.g. customized multi-timeframe moving averages).
2. **Custom AI Models**: Custom inference blocks (e.g. specialized regime detection predictors, classification models).
3. **Risk Modules**: Target drawdown protections or custom daily risk limit calculations.
4. **News Sentiment Filters**: Customized sentiment triggers mapping specific news categories.
5. **Mathematical Operators**: Advanced operations (e.g. regressions, standard deviation boundaries, correlation checks).
6. **Portfolio Conditions**: Dynamic checks (e.g. asset weight caps, margin limits).
7. **Time/Session Filters**: Trading window schedules (e.g. active trading times, holiday exclusions).
8. **User-Created Extensions**: Extensibility hooks for custom user calculations.

# Multi-Agent AI Orchestration Platform — Agent Lifecycle & Registry

> Service registries, heartbeat tracking protocols, and unified RPC/REST execution interfaces.

---

## 1. Agent Discovery & Registry Schema

Every AI sub-service (e.g. Trend Analyzer, Pattern Scanner, News Intelligence Engine) registers itself with the orchestrator on startup.

```
       [ AI service Node startup ]
                    │
                    ▼
     ┌─────────────────────────────┐
     │   Post registration block   │
     │      (ServiceRegistry)      │
     └──────────────┬──────────────┘
                    ├─► Service ID & Type
                    ├─► Capability Manifest
                    ├─► Dependency Definitions
                    │
                    ▼
       [ Active Registry Hash Store ] (Redis DB 7)
```

### 1.1 Service Interface Contract
Services register their capabilities using this payload schema:

```json
{
  "service_id": "srv_pattern_recognition_01",
  "service_type": "pattern_recognition",
  "endpoint": "http://10.0.0.15:8002",
  "capabilities": ["candlestick_matching", "harmonic_patterns"],
  "dependencies": ["technical_analysis"],
  "heartbeat_interval_seconds": 5,
  "max_concurrency": 16,
  "status": "INITIALIZING"
}
```

---

## 2. Heartbeat & Lifecycle State Machine

The orchestrator monitors service health using periodic heartbeats.

```
                ┌───────────────────┐
                │   Unregistered    │
                └─────────┬─────────┘
                          │ registration
                          ▼
                ┌───────────────────┐
         ┌─────►│    Initializing   │
         │      └─────────┬─────────┘
         │                │ init complete
         │            ┌───▼───┐
         │            │ Ready │◄────────┐
         │            └───┬───┘         │
         │                │             │
         │   heartbeat    ▼   heartbeat │ heartbeat
         │   timeout    ┌───┐ recover   │ recover
         └──────────────┤Out│───────────┼──────────┐
                        └───┘           │          │
                                        ▼          ▼
                                     ┌────┐     ┌─────┐
                                     │Dead│     │Busy │
                                     └────┘     └─────┘
```

### Lifecycle States
1. **`UNREGISTERED`**: Node is offline.
2. **`INITIALIZING`**: Node is booting and loading ML weights.
3. **`READY`**: Ready to accept execution tasks.
4. **`BUSY`**: Concurrency limit reached.
5. **`OUT`**: Heartbeat missed twice.
6. **`DEAD`**: Heartbeat missed indefinitely or explicitly shut down.

---

## 3. Base Service RPC Interfaces

The platform uses lightweight gRPC or HTTP JSON-RPC interfaces to dispatch execution tasks:

```python
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgentTask(ABC):
    """
    Abstract contract for agent task execution.
    """
    @abstractmethod
    async def initialize(self, config: Dict[str, Any]) -> bool:
        """Loads configuration and models."""
        pass

    @abstractmethod
    async def execute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes core agent task.
        Returns a dictionary containing task results.
        """
        pass

    @abstractmethod
    async def shutdown(self) -> bool:
        """Gracefully releases resources."""
        pass
```

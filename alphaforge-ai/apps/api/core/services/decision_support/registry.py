import abc
from typing import List, Dict, Any
import pandas as pd
from core.services.decision_support.models import EvidenceObject

class EvidenceProvider(abc.ABC):
    """
    Abstract interface that all analytical modules must implement to produce
    standardized evidence objects.
    """
    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @abc.abstractmethod
    def fetch_evidence(self, symbol: str, timeframe: str, df: pd.DataFrame, ta_data: Dict[str, Any]) -> List[EvidenceObject]:
        pass

class EvidenceRegistry:
    """
    Thread-safe registry for managing active analytical evidence providers.
    """
    def __init__(self):
        self._providers: Dict[str, EvidenceProvider] = {}

    def register_provider(self, provider: EvidenceProvider):
        self._providers[provider.name] = provider

    def unregister_provider(self, name: str):
        if name in self._providers:
            del self._providers[name]

    def get_providers(self) -> List[EvidenceProvider]:
        return list(self._providers.values())

# Global registry instance
evidence_registry = EvidenceRegistry()

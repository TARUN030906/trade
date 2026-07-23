import logging
from typing import List, Dict, Any

from core.services.assistant.intent import IntentClassifier
from core.services.assistant.evidence import EvidenceCollector
from core.services.assistant.conflict import ConflictAnalyzer
from core.services.assistant.builder import ContextBuilder
from core.services.assistant.models import ResearchContextPackage

logger = logging.getLogger(__name__)

class ResearchContextService:
    """
    Research Context Service.
    Builds the reusable domain ResearchContextPackage container.
    """

    @classmethod
    def reconstruct_context(
        cls, 
        query: str, 
        workspace_id: str,
        active_instruments: List[str] = None
    ) -> ResearchContextPackage:
        """
        Coordinates full context extraction, classification, evidence scoring
        and builds a fresh ResearchContextPackage for downstream LLM generation.
        """
        # 1. Intent Detection
        detected_intent, intent_conf, instruments, timeframes = IntentClassifier.classify(query)
        
        # Override instruments if workspace sends explicit active selection
        if active_instruments:
            instruments = list(set(instruments + active_instruments))
            
        # 2. Context Retrieval & Evidence Collection
        supporting_evidence, conflicting_evidence = EvidenceCollector.collect_evidence(
            instruments=instruments,
            timeframes=timeframes,
            intent=detected_intent,
            workspace_id=workspace_id
        )
        
        # 3. Conflict Analysis & Confidence Indexing
        confidence, supporting_factors, conflicting_factors = ConflictAnalyzer.analyze_conflicts(
            supporting_evidence, 
            conflicting_evidence
        )
        
        # Adjust confidence index based on intent classification confidence
        adjusted_confidence = (confidence + intent_conf) / 2.0

        # 4. Synthesize context package
        context_package = ContextBuilder.build_context_package(
            query=query,
            detected_intent=detected_intent,
            workspace_id=workspace_id,
            instruments=instruments,
            timeframes=timeframes,
            supporting_evidence=supporting_evidence,
            conflicting_evidence=conflicting_evidence,
            confidence=adjusted_confidence
        )

        return context_package

# Instantiate global state
research_context_service = ResearchContextService()

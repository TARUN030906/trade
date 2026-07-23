import logging
import time
from typing import List, Dict, Any
from core.services.assistant.models import ResearchContextPackage, ExplainabilityReport
from core.services.assistant.conflict import ConflictAnalyzer

logger = logging.getLogger(__name__)

class ExplainabilityManager:
    """
    Explainability Manager for AlphaForge AI Research Assistant.
    Generates reference citations, lists supporting/conflicting factors,
    and returns known system limitations.
    """

    @classmethod
    def generate_report(cls, context: ResearchContextPackage) -> ExplainabilityReport:
        """
        Derives an explainable citation metadata audit report from the context package.
        """
        # Re-derive supporting and conflicting reasons for transparency
        _, supporting_factors, conflicting_factors = ConflictAnalyzer.analyze_conflicts(
            context.supporting_evidence,
            context.conflicting_evidence
        )

        # Build list of referenced modules
        referenced_modules = []
        for src in context.retrieval_metadata.get("evidence_sources", []):
            referenced_modules.append(f"core.services.{src}")
        if not referenced_modules:
            referenced_modules = ["core.services.market_data", "core.services.ta"]

        # Derive known limitations based on intent and dataset coverage
        known_limitations = []
        if context.confidence < 0.6:
            known_limitations.append("Relatively high degree of conflict between technical indicators and sentiment indexes.")
        if not context.instruments:
            known_limitations.append("No active instrument specified, using default index indicators (NIFTY).")
        else:
            inst = context.instruments[0].upper()
            if inst in ["NIFTY", "RELIANCE", "INFY"]:
                pass
            else:
                known_limitations.append(f"Standard index indicators are used as sector proxy metrics for '{inst}'.")

        known_limitations.append("Platform data is delayed by 15-minute simulated backpressure queues.")
        known_limitations.append("Predictions and indicators do NOT guarantee future market returns.")

        return ExplainabilityReport(
            context_id=context.context_id,
            detected_intent=context.detected_intent,
            supporting_factors=supporting_factors,
            conflicting_factors=conflicting_factors,
            confidence_score=context.confidence,
            known_limitations=known_limitations,
            referenced_modules=referenced_modules,
            timestamp=time.time()
        )

from typing import List, Dict, Any
from core.services.decision_support.models import EvidenceObject, ConflictReport, SignalDirection
from core.services.decision_support.weighting import weighting_engine

class ConflictResolutionEngine:
    """
    Scans aggregated evidence to detect contradictions (e.g. Bullish pattern in Bearish Regime)
    and determines the dominant direction along with supporting and contradicting components.
    """
    def resolve_conflicts(self, evidence_list: List[EvidenceObject]) -> ConflictReport:
        if not evidence_list:
            return ConflictReport(
                conflict_summary="No evidence objects available to analyze.",
                dominant_evidence=[],
                supporting_evidence=[],
                contradicting_evidence=[]
            )

        # 1. Calculate weighted impact per direction
        impacts = weighting_engine.compute_weighted_impact(evidence_list)
        
        # Determine dominant direction
        dominant_dir = SignalDirection.NEUTRAL
        if impacts[SignalDirection.BULLISH] > impacts[SignalDirection.BEARISH]:
            dominant_dir = SignalDirection.BULLISH
        elif impacts[SignalDirection.BEARISH] > impacts[SignalDirection.BULLISH]:
            dominant_dir = SignalDirection.BEARISH

        # Group modules by relation to dominant direction
        dominant_modules = []
        supporting_modules = []
        contradicting_modules = []

        for ev in evidence_list:
            weight = weighting_engine.get_effective_weight(ev)
            desc = f"{ev.source_module}:{ev.evidence_type.value}:{ev.signal_direction.value}(w={weight:.2f})"
            
            if ev.signal_direction == dominant_dir:
                supporting_modules.append(desc)
                if weight > 0.6:  # Strong weights define dominant drivers
                    dominant_modules.append(f"{ev.source_module} ({ev.evidence_type.value})")
            elif ev.signal_direction != SignalDirection.NEUTRAL:
                contradicting_modules.append(desc)
            else:
                supporting_modules.append(desc)

        # 2. Formulate conflict explanation summaries
        summary_parts = []
        if dominant_dir == SignalDirection.NEUTRAL:
            summary_parts.append("Market direction is fully neutral/balanced.")
        else:
            summary_parts.append(f"Dominant direction is {dominant_dir.value} driven primarily by {', '.join(dominant_modules[:2])}.")
            
        if len(contradicting_modules) > 0:
            summary_parts.append(f"Detected {len(contradicting_modules)} conflicting signals: {', '.join(contradicting_modules[:2])}.")
        else:
            summary_parts.append("No material counter-evidence was detected.")

        return ConflictReport(
            conflict_summary=" ".join(summary_parts),
            dominant_evidence=dominant_modules,
            supporting_evidence=supporting_modules,
            contradicting_evidence=contradicting_modules
        )

# Global resolver instance
conflict_resolution_engine = ConflictResolutionEngine()

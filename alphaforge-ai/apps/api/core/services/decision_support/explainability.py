from typing import List
from datetime import datetime
from core.services.decision_support.models import EvidenceObject, ExplainabilityReport, ConfidenceReport, SignalDirection

class ExplainabilityEngine:
    """
    Translates mathematical confidence vectors and signal directives into
    transparent, human-readable explanations.
    """
    def generate_explanations(
        self,
        evidence_list: List[EvidenceObject],
        conf: ConfidenceReport,
        dominant_dir: SignalDirection
    ) -> ExplainabilityReport:
        
        contributing = []
        disagreeing = []
        evidence_descriptions = []
        
        for ev in evidence_list:
            desc = f"{ev.source_module} ({ev.evidence_type.value}: {ev.signal_direction.value})"
            evidence_descriptions.append(desc)
            
            if ev.signal_direction == dominant_dir:
                contributing.append(ev.source_module)
            elif ev.signal_direction != SignalDirection.NEUTRAL:
                disagreeing.append(ev.source_module)

        # Build natural language reasoning explanation
        reason_parts = [
            f"Overall confidence of {MathRoundPct(conf.overall_confidence)}% was calculated."
        ]
        
        if conf.agreement_score > 0.8:
            reason_parts.append("High alignment across intelligence modules reinforces this directive.")
        elif conf.agreement_score < 0.6:
            reason_parts.append("Significant disagreement between modules was resolved by weighting reputation.")

        if conf.data_completeness < 0.6:
            reason_parts.append("Note: Data completeness is low; several expected analytics streams were not available.")

        # Determine missing sensors
        expected = {"TECHNICAL_ANALYSIS", "PATTERN_RECOGNITION", "NEWS_INTELLIGENCE", "OPTIONS_ANALYTICS", "RISK_ENGINE"}
        present = set(ev.source_module for ev in evidence_list)
        missing = list(expected - present)

        # Formulate limitations list
        limitations = []
        if conf.data_completeness < 0.5:
            limitations.append("Completeness is below critical threshold - report could be biased.")
        if len(disagreeing) > 0:
            limitations.append(f"Technical discordance exists; {', '.join(set(disagreeing))} registered opposing signals.")

        return ExplainabilityReport(
            evidence_used=evidence_descriptions,
            confidence_reason=" ".join(reason_parts),
            contributing_modules=list(set(contributing)),
            disagreeing_modules=list(set(disagreeing)),
            known_limitations=limitations,
            missing_information=missing,
            timestamp=datetime.utcnow().isoformat()
        )

def MathRoundPct(val: float) -> int:
    return int(round(val * 100))

# Global explainability engine instance
explainability_engine = ExplainabilityEngine()

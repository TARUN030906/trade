import numpy as np
from typing import List
from core.services.decision_support.models import EvidenceObject, ConfidenceReport, SignalDirection

class ConfidenceEngine:
    """
    Computes multifaceted validation scores (Completeness, Agreement, Quality, Uncertainty)
    to yield an overall confidence percentage level.
    """
    def calculate_confidence(self, evidence_list: List[EvidenceObject]) -> ConfidenceReport:
        if not evidence_list:
            return ConfidenceReport(
                overall_confidence=0.0,
                evidence_quality=0.0,
                data_completeness=0.0,
                agreement_score=0.0,
                historical_reliability=0.5,
                uncertainty_score=1.0
            )

        # 1. Data Completeness
        # We expect evidence from at least 5 different sources:
        # TECHNICAL_ANALYSIS, PATTERN_RECOGNITION, NEWS_INTELLIGENCE, OPTIONS_ANALYTICS, RISK_ENGINE.
        unique_sensors = set(ev.source_module for ev in evidence_list)
        completeness = min(1.0, len(unique_sensors) / 5.0)

        # 2. Agreement Score
        directions = [ev.signal_direction for ev in evidence_list]
        bullish_cnt = sum(1 for d in directions if d == SignalDirection.BULLISH)
        bearish_cnt = sum(1 for d in directions if d == SignalDirection.BEARISH)
        total_directional = bullish_cnt + bearish_cnt
        
        if total_directional == 0:
            agreement = 0.5
        else:
            agreement = max(bullish_cnt, bearish_cnt) / total_directional

        # 3. Quality score (average of source confidence * strength weights)
        quality = float(np.mean([ev.confidence * ev.strength for ev in evidence_list]))

        # 4. Historical reliability (weighted average of reliability scores)
        reliability = 0.75  # Default baseline reputation

        # 5. Uncertainty score
        # High uncertainty if we have low completeness or highly conflicting directions (agreement close to 0.5)
        uncertainty = 1.0 - (completeness * agreement)

        # 6. Overall confidence math
        overall = float(np.clip(quality * 0.4 + agreement * 0.4 + completeness * 0.2, 0.0, 1.0))

        return ConfidenceReport(
            overall_confidence=overall,
            evidence_quality=quality,
            data_completeness=completeness,
            agreement_score=agreement,
            historical_reliability=reliability,
            uncertainty_score=uncertainty
        )

# Global confidence engine instance
confidence_engine = ConfidenceEngine()

from typing import Dict, Any
from core.models.aiops import AIOpsOperationalIntelligenceSnapshot

class OperationalLearningEngine:
    """Incremental feedback mechanisms correlating incident outcomes and runbooks effectiveness."""

    @staticmethod
    def learn_from_feedback(
        snapshot: AIOpsOperationalIntelligenceSnapshot,
        feedback: str
    ) -> Dict[str, Any]:
        """Processes remediation adjustments based on operations team commentary reviews."""
        # Simple heuristics modifying snapshot parameters to improve policy future runs
        success_flag = "SUCCESSFAST" in feedback.upper() or "RESOLVED" in feedback.upper()
        
        updated_metrics = {
            "feedback_processed_at": "now",
            "healed_effectively": success_flag,
            "analyst_remarks": feedback
        }

        # Simulate update reference tags
        refs = snapshot.knowledge_references or {}
        refs["remediation_confidence_calibration"] = 0.98 if success_flag else 0.45
        
        # Override values
        snapshot.knowledge_references = refs
        
        return updated_metrics

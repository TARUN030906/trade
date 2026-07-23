from typing import Dict, Any
from core.models.aiops import AIOpsRemediationPolicy

class RemediationPolicyEngine:
    """Evaluates metrics against configurable policy limits to determine healing actions."""

    @staticmethod
    def evaluate_policy(policy: AIOpsRemediationPolicy, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Validates if current state violates target policy parameters."""
        conditions = policy.conditions or {}
        triggered = False
        details = []

        for metric_name, limit_val in conditions.items():
            if metric_name in metrics:
                current_val = float(metrics[metric_name])
                limit = float(limit_val)
                # Assume violation check if metric exceeds limit (e.g. cpu > 80)
                if current_val > limit:
                    triggered = True
                    details.append(f"Metric {metric_name} ({current_val}) breached policy threshold ({limit})")

        return {
            "policy_id": str(policy.id) if hasattr(policy, "id") else "mocked-policy-id",
            "policy_name": policy.name,
            "remediation_action": policy.action_type,
            "policy_breached": triggered,
            "trigger_details": details,
            "requires_manual_approval": policy.approvals_required and not policy.auto_execute
        }

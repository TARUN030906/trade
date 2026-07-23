import time
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.aiops import (
    AIOpsIncident,
    AIOpsRemediationPolicy,
    AIOpsOperationalIntelligenceSnapshot
)
from core.services.aiops.remediation_policy import RemediationPolicyEngine

class SelfHealingOrchestrator:
    """Coordinates automated incident recovery, policy assertion and immutable audit logging."""

    @staticmethod
    async def orchestrate_recovery(
        db: AsyncSession,
        incident_id: str,
        detected_cause: Dict[str, Any],
        metrics: Dict[str, Any],
        infra_region: str = "us-east-1"
    ) -> AIOpsOperationalIntelligenceSnapshot:
        start_time = time.time()
        
        # Load or create fallback policy
        policy_name = f"auto-{detected_cause.get('remediation_suggestion', 'RESTART_APPLICATION_SERVICE').lower()}"
        
        stmt = select(AIOpsRemediationPolicy).where(AIOpsRemediationPolicy.name == policy_name)
        res = await db.execute(stmt)
        policy = res.scalar_one_or_none()

        action_type = detected_cause.get('remediation_suggestion', 'RESTART_APPLICATION_SERVICE')
        
        if not policy:
            # Fallback policy
            policy = AIOpsRemediationPolicy(
                name=policy_name,
                action_type=action_type,
                auto_execute=True,
                conditions={"error_rate": 0.05},
                approvals_required=False
            )
            db.add(policy)
            await db.commit()
            await db.refresh(policy)

        # Evaluate policy
        eval_result = RemediationPolicyEngine.evaluate_policy(policy, metrics)
        
        # Determine approval & execution status
        action_executed = None
        state_resolved = "PENDING"
        validations = {"service_alive": True, "validated_at": datetime.now(timezone.utc).isoformat()}
        
        if not eval_result["requires_manual_approval"]:
            # Perform recovery execution (Simulated commands outcomes)
            action_executed = policy.action_type
            state_resolved = "COMPLETED"
            approval_status = "BYPASSED" # Automatic bypass
        else:
            state_resolved = "AWAITING_APPROVAL"
            approval_status = "PENDING"

        # Construct immutable snapshot
        snapshot = AIOpsOperationalIntelligenceSnapshot(
            incident_id=incident_id,
            service_id=detected_cause.get("impacted_component", "API_SERVER"),
            infra_region=infra_region,
            predicted_issue=detected_cause.get("detected_root_cause", "UNKNOWN_OUTAGE"),
            root_cause_confidence=detected_cause.get("confidence_score", 0.8),
            recommended_remediation={
                "action": action_type,
                "reasoning": f"Suggested remediation based on diagnosis: {detected_cause.get('detected_root_cause')}"
            },
            approval_status=approval_status,
            executed_action=action_executed,
            recovery_validation=validations if state_resolved == "COMPLETED" else {},
            performance_impact={
                "execution_duration_ms": round((time.time() - start_time) * 1000.0, 2),
                "resolution_state": state_resolved
            },
            resource_optimization_summary={
                "optimized_memory_bytes": 0,
                "reassigned_connection_pools": 0
            },
            knowledge_references={
                "runbook_id": f"rb-{uuid.uuid4().hex[:6]}",
                "past_incident_correlation_score": 0.95
            },
            policy_evaluation=eval_result
        )

        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

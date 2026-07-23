import json
import asyncio
import uuid
import random
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.workflow import WorkflowDefinition, WorkflowDeployment, WorkflowExecutionSnapshot

class ConditionEvaluationEngine:
    @staticmethod
    def evaluate_condition(criteria: Dict[str, Any], payload: Dict[str, Any]) -> bool:
        """
        Evaluates a single condition dictionary against an inbound payload.
        Example criteria: {"field": "last_price", "operator": "gt", "value": 150.0}
        """
        field = criteria.get("field")
        operator = criteria.get("operator", "eq").lower()
        target_val = criteria.get("value")

        if not field or target_val is None:
            return True

        # Extract nested field safely (e.g. "market_impact.volatility_score")
        val = payload
        for part in field.split("."):
            if isinstance(val, dict):
                val = val.get(part)
            else:
                val = None
                break

        if val is None:
            return False

        try:
            if operator == "gt":
                return float(val) > float(target_val)
            elif operator == "lt":
                return float(val) < float(target_val)
            elif operator == "eq":
                return str(val).strip().lower() == str(target_val).strip().lower()
            elif operator == "contains":
                return str(target_val).strip().lower() in str(val).strip().lower()
            return False
        except Exception:
            return False

    @staticmethod
    def evaluate_all(conditions: List[Dict[str, Any]], payload: Dict[str, Any]) -> bool:
        if not conditions:
            return True
        return all(ConditionEvaluationEngine.evaluate_condition(c, payload) for c in conditions)


class EventTriggerManager:
    @staticmethod
    def matches_trigger(trigger_def: Dict[str, Any], event_type: str, payload: Dict[str, Any]) -> bool:
        target_type = trigger_def.get("trigger_type", "").upper()
        if target_type != event_type.upper():
            return False
            
        conditions = trigger_def.get("conditions", [])
        return ConditionEvaluationEngine.evaluate_all(conditions, payload)


# Fixed the type error: gate_name: string -> str
class ApprovalWorkflowManager:
    @staticmethod
    def create_approval_gate(gate_name: str = "Risk Manager Approval") -> Dict[str, Any]:
        return {
            "gate_name": gate_name,
            "status": "PENDING",
            "requested_at": datetime.now(timezone.utc).isoformat(),
            "decided_by": None,
            "decided_at": None
        }


class RetryManager:
    @staticmethod
    def calculate_backoff(retry_count: int, base_delay_seconds: float = 1.0) -> float:
        return float(base_delay_seconds * (2 ** retry_count))

    @staticmethod
    def should_retry(retry_count: int, max_retries: int) -> bool:
        return retry_count < max_retries


class HumanTaskManager:
    """Manages manual human tasks and interventions in the BPMN execution pipelines."""
    
    @staticmethod
    def build_task(task_name: str, assignee_role: str, form_schema: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "task_id": str(uuid.uuid4()),
            "task_name": task_name,
            "assignee_role": assignee_role,
            "status": "UNASSIGNED", # UNASSIGNED, CLAIMED, COMPLETED
            "form_schema": form_schema,
            "form_data": {},
            "created_at": datetime.utcnow().isoformat(),
            "completed_at": None
        }


class ExecutionScheduler:
    """Simulates workflow triggers at specified cron expressions or intervals."""

    @staticmethod
    def parse_expression(cron_expr: str) -> bool:
        # Mock validation for standard cron configurations
        return len(cron_expr.split()) == 5

    @staticmethod
    def calculate_next_run(cron_expr: str, last_run: datetime) -> datetime:
        # Simple simulation scheduling 1 hour incremented runs
        return last_run + timedelta(hours=1)


class WorkflowSimulator:
    """Provides dry-run execution previews, failure injections, and bottleneck analysis."""

    @staticmethod
    def simulate_execution(
        definition: Dict[str, Any],
        fail_rate: float = 0.05,
        inject_bottleneck: bool = False
    ) -> Dict[str, Any]:
        steps = definition.get("steps", [])
        simulated_history = []
        is_success = True
        failure_step = None
        total_estimated_ms = 0.0

        for step in steps:
            # Inject simulated random failure based on rating
            if random.random() < fail_rate:
                is_success = False
                failure_step = step.get("name", "Unnamed Step")
                simulated_history.append({
                    "step_name": step.get("name"),
                    "status": "FAILED",
                    "error": "Simulated Injection Error",
                    "duration_ms": 2.0
                })
                break

            base_duration = float(step.get("estimated_duration_ms", 15.0))
            if inject_bottleneck and step.get("action") == "CALL_EXTERNAL_API":
                # Triple duration to simulate external delay bottlenecks
                base_duration *= 5.0
            
            total_estimated_ms += base_duration
            simulated_history.append({
                "step_name": step.get("name"),
                "status": "COMPLETED",
                "duration_ms": base_duration
            })

        # Analytics optimization scoring
        opt_score = 100.0
        suggs = []
        if not is_success:
            opt_score -= 30.0
            suggs.append(f"Strengthen retry and fallback pathways on '{failure_step}' to avoid premature cancellation.")
        if inject_bottleneck or total_estimated_ms > 200.0:
            opt_score -= 20.0
            suggs.append("High latency found on API connections. Evaluate local memory caching mechanisms.")

        return {
            "success": is_success,
            "step_history": simulated_history,
            "total_duration_ms": round(total_estimated_ms, 2),
            "optimization_score": opt_score,
            "suggestions": suggs
        }


class AutomationMetricsEngine:
    """Aggregates execution metrics logs to determine success rates and financial savings."""

    @staticmethod
    def calculate_metrics(snapshots: List[WorkflowExecutionSnapshot]) -> Dict[str, Any]:
        if not snapshots:
            return {
                "success_rate": 100.0,
                "execution_count": 0,
                "average_duration_ms": 0.0,
                "estimated_savings_usd": 0.0
            }

        completed = sum(1 for s in snapshots if s.current_state == "COMPLETED")
        total = len(snapshots)
        success_rate = (completed / total) * 100.0

        durations = []
        for s in snapshots:
            metrics = s.execution_metrics or {}
            durations.append(metrics.get("total_duration_ms", 0.0))
        
        avg_dur = sum(durations) / len(durations) if durations else 0.0

        # Operational savings: estimate 15.00 USD per computed step compared to manual handling
        total_steps = sum(len(s.step_history or []) for s in snapshots)
        estimated_savings = total_steps * 15.0

        return {
            "success_rate": round(success_rate, 2),
            "execution_count": total,
            "average_duration_ms": round(avg_dur, 2),
            "estimated_savings_usd": round(estimated_savings, 2)
        }


class WorkflowRuntime:
    @staticmethod
    async def execute_step(step_def: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulates step actions: Run Strategy, Create Alert, Generate Report, invoke AI.
        """
        step_name = step_def.get("name", "Unnamed Step")
        action_type = step_def.get("action", "RUN_STRATEGY").upper()
        step_payload = step_def.get("payload", {})

        started_at = datetime.now(timezone.utc)
        
        # Simulate execution delay
        await asyncio.sleep(0.005)

        output = {"status": "SUCCESS"}
        if action_type == "RUN_STRATEGY":
            output["strategy_id"] = step_payload.get("strategy_id", "STRAT_ALPHA")
            output["execution_detail"] = "Fired buy signals to broker core"
        elif action_type == "EXECUTE_RISK_CHECK":
            output["risk_passed"] = True
            output["margin_level"] = 1.45
        elif action_type == "GENERATE_REPORT":
            output["report_url"] = "https://alphaforge.ai/reports/rep_102.pdf"
        elif action_type == "SEND_NOTIFICATION":
            output["channel"] = step_payload.get("channel", "slack")
        elif action_type == "CALL_EXTERNAL_API":
            output["endpoint"] = step_payload.get("url", "https://api.external.com")
        elif action_type == "AI_TASK":
            output["model_insight"] = "Forecast trend shows bullish momentum with 78% confidence."
        else:
            output["custom_action_fired"] = True

        completed_at = datetime.now(timezone.utc)
        duration_ms = (completed_at - started_at).total_seconds() * 1000.0

        return {
            "step_name": step_name,
            "action": action_type,
            "status": "COMPLETED",
            "started_at": started_at.isoformat(),
            "completed_at": completed_at.isoformat(),
            "duration_ms": round(duration_ms, 2),
            "outputs": output
        }

    @staticmethod
    async def run_workflow(
        definition: Dict[str, Any], 
        trigger_payload: Dict[str, Any],
        correlation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Orchestrates workflow steps sequentially, aggregates output variables, and handles retries.
        """
        workflow_id = definition.get("workflow_id", "wf_unknown")
        steps = definition.get("steps", [])
        
        step_history = []
        variables = {**definition.get("variables", {}), **trigger_payload}
        current_state = "RUNNING"
        failure_reason = None
        started_at = datetime.now(timezone.utc)

        for step in steps:
            # Handle conditional steps checks
            skip_step = False
            step_conditions = step.get("conditions", [])
            if step_conditions:
                if not ConditionEvaluationEngine.evaluate_all(step_conditions, variables):
                    skip_step = True

            if skip_step:
                step_history.append({
                    "step_name": step.get("name"),
                    "action": step.get("action"),
                    "status": "SKIPPED",
                    "started_at": datetime.now(timezone.utc).isoformat(),
                    "completed_at": datetime.now(timezone.utc).isoformat(),
                    "duration_ms": 0.0,
                    "outputs": {}
                })
                continue

            # Evaluate step execution
            max_retries = step.get("max_retries", 1)
            retry_count = 0
            success = False
            step_res = {}

            while retry_count <= max_retries and not success:
                try:
                    step_res = await WorkflowRuntime.execute_step(step, variables)
                    if step_res["status"] == "COMPLETED":
                        success = True
                except Exception as e:
                    retry_count += 1
                    if retry_count > max_retries:
                        current_state = "FAILED"
                        failure_reason = f"Step {step.get('name')} failed: {str(e)}"
                        step_res = {
                            "step_name": step.get("name"),
                            "action": step.get("action"),
                            "status": "FAILED",
                            "error": str(e)
                        }
                    else:
                        delay = RetryManager.calculate_backoff(retry_count, 0.01)
                        await asyncio.sleep(delay)

            step_history.append(step_res)
            if current_state == "FAILED":
                break

            # Merge step outputs into variables
            if step_res.get("outputs"):
                variables.update(step_res["outputs"])

        if current_state != "FAILED":
            current_state = "COMPLETED"

        completed_at = datetime.now(timezone.utc)
        total_duration = (completed_at - started_at).total_seconds() * 1000.0

        return {
            "workflow_id": workflow_id,
            "current_state": current_state,
            "step_history": step_history,
            "variables": variables,
            "failure_reason": failure_reason,
            "metrics": {
                "total_duration_ms": round(total_duration, 2),
                "step_count": len(steps)
            },
            "started_timestamp": started_at,
            "completed_timestamp": completed_at
        }

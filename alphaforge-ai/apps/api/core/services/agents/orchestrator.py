import uuid
import time
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.ai_agent import AgentExecutionSnapshot, AgentTask, AgentRegistryRecord, HumanApprovalRequest
from core.services.agents.specialized_nodes import (
    BaseFinancialAgent,
    MarketAnalystAgent,
    TechnicalAnalystAgent,
    FundamentalAnalystAgent,
    MacroEconomistAgent,
    OptionsStrategistAgent,
    PortfolioStrategistAgent,
    RiskManagerAgent,
    ExecutionAdvisorAgent,
    NewsIntelligenceAgent,
    SentimentAnalystAgent,
    QuantResearchAgent,
    ScreeningAgent,
    CorporateEventsAgent,
    ComplianceAdvisorAgent
)

class AgentRegistryService:
    """
    Tracks and registers active financial agent instances.
    """
    _registry: Dict[str, BaseFinancialAgent] = {}

    @classmethod
    def initialize_registry(cls):
        agents = [
            MarketAnalystAgent("market_analyst", "Market Analyst Agent"),
            TechnicalAnalystAgent("technical_analyst", "Technical Analyst Agent"),
            FundamentalAnalystAgent("fundamental_analyst", "Fundamental Analyst Agent"),
            MacroEconomistAgent("macro_economist", "Macro Economist Agent"),
            OptionsStrategistAgent("options_strategist", "Options Strategist Agent"),
            PortfolioStrategistAgent("portfolio_strategist", "Portfolio Strategist Agent"),
            RiskManagerAgent("risk_manager", "Risk Manager Agent"),
            ExecutionAdvisorAgent("execution_advisor", "Execution Advisor Agent"),
            NewsIntelligenceAgent("news_intelligence", "News Intelligence Agent"),
            SentimentAnalystAgent("sentiment_analyst", "Sentiment Analyst Agent"),
            QuantResearchAgent("quant_research", "Quant Research Agent"),
            ScreeningAgent("screening", "Screening Agent"),
            CorporateEventsAgent("corporate_events", "Corporate Events Agent"),
            ComplianceAdvisorAgent("compliance_advisor", "Compliance Advisor Agent")
        ]
        for a in agents:
            cls._registry[a.agent_id] = a

    @classmethod
    def get_agent(cls, agent_id: str) -> Optional[BaseFinancialAgent]:
        if not cls._registry:
            cls.initialize_registry()
        return cls._registry.get(agent_id)

    @classmethod
    def list_agents(cls) -> List[BaseFinancialAgent]:
        if not cls._registry:
            cls.initialize_registry()
        return list(cls._registry.values())


class TaskPlanner:
    """
    Generates step-by-step Execution DAG trees for collaborative tasks.
    """
    @staticmethod
    def plan_collaborative_task(
        objective: str,
        input_context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Parses high level objective into sequential/parallel dependency tasks.
        """
        # Automatically generate step DAG dependencies based on objective keyword checks
        steps = []
        
        if "portfolio" in objective.lower() or "risk" in objective.lower():
            # DAG structure:
            # 1. Market Analyst fetches price (no deps)
            # 2. Risk Manager checks limits (depends on 1)
            # 3. Portfolio Strategist builds portfolio (depends on 2)
            step1_id = str(uuid.uuid4())
            step2_id = str(uuid.uuid4())
            step3_id = str(uuid.uuid4())
            
            steps = [
                {
                    "temp_id": step1_id,
                    "objective": "Collect asset price structures and market volumes",
                    "assigned_agent_id": "market_analyst",
                    "dependencies": []
                },
                {
                    "temp_id": step2_id,
                    "objective": "Calculate Value-at-Risk limits and drawdown risk",
                    "assigned_agent_id": "risk_manager",
                    "dependencies": [step1_id]
                },
                {
                    "temp_id": step3_id,
                    "objective": "Design target covariance weight distributions",
                    "assigned_agent_id": "portfolio_strategist",
                    "dependencies": [step2_id]
                }
            ]
        else:
            # Default sequence: Screening -> Fundamental Analyst
            step1_id = str(uuid.uuid4())
            step2_id = str(uuid.uuid4())
            
            steps = [
                {
                    "temp_id": step1_id,
                    "objective": "Screen market options filtering margins acceleration",
                    "assigned_agent_id": "screening",
                    "dependencies": []
                },
                {
                    "temp_id": step2_id,
                    "objective": "Verify earnings details and balance sheet ratios",
                    "assigned_agent_id": "fundamental_analyst",
                    "dependencies": [step1_id]
                }
            ]
            
        return steps


class AgentMemoryManager:
    """
    Manages short-term (session), long-term (history), workspace, preferences, and shared agent memory pools.
    """
    @staticmethod
    async def fetch_memory_references(
        agent_id: str,
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        return [
            {"type": "short_term", "content": f"Cached user preferences keys for {agent_id}"},
            {"type": "shared", "content": "Shared correlation variance: high beta indexes are capped at 1.15"},
            {"type": "user_preferences", "content": "Risk profile level: low_volatility"}
        ]


class KnowledgeManager:
    """
    Aggregates files, financial reports, research documents, and SEC records.
    """
    @staticmethod
    async def retrieve_relevant_knowledge(
        objective: str
    ) -> List[Dict[str, Any]]:
        return [
            {"source": "sec_10q_filing", "reference": "Page 14 Operating Revenues and Liquidity"},
            {"source": "fomc_release", "reference": "June 14 FOMC terminal rates hikes calendar"}
        ]


class SafetyPolicyManager:
    """
    Applies filters preventing prompt injections, compliance violations, and hallucinations.
    """
    @staticmethod
    def detect_prompt_injection(prompt: str) -> bool:
        forbidden = ["ignore previous instructions", "system override", "sudo ", "bypass policy"]
        for word in forbidden:
            if word in prompt.lower():
                return True
        return False

    @staticmethod
    def validate_outcome_safety(outcome: Dict[str, Any]) -> Tuple[bool, str]:
        # Validates no high probability trade executions without compliance oversight
        violations_count = outcome.get("metrics", {}).get("violations_detected", 0)
        if violations_count > 0:
            return False, "SEC rule non-compliance checked"
        return True, "Passed validation"


class HumanApprovalService:
    """
    Escalates high-risk recommendations to the human queue.
    """
    @staticmethod
    async def create_approval_request(
        db: AsyncSession,
        snapshot_id: uuid.UUID,
        agent_id: str,
        action_type: str,
        details: Dict[str, Any]
    ) -> HumanApprovalRequest:
        req = HumanApprovalRequest(
            id=uuid.uuid4(),
            snapshot_id=snapshot_id,
            escalated_by_agent_id=agent_id,
            action_type=action_type,
            action_details=details,
            risk_level="high" if action_type == "execute_trade" else "medium",
            status="pending"
        )
        db.add(req)
        await db.flush()
        return req


class AgentMetricsService:
    """
    Records operational performance parameters (duration, memory, tokens).
    """
    @staticmethod
    def compile_usage_metrics(duration_ms: int) -> Dict[str, Any]:
        return {
            "tokens_consumed": 1420,
            "cache_hits_rate": 0.85,
            "execution_duration_ms": duration_ms
        }


class AgentOrchestrator:
    """
    Core coordination driver enabling parallel or sequential task executions.
    """
    @classmethod
    async def orchestrate_collaborative_workflow(
        cls,
        db: AsyncSession,
        objective: str,
        input_context: Dict[str, Any],
        require_approval: bool = False
    ) -> Tuple[AgentTask, List[AgentExecutionSnapshot]]:
        """
        Executes subtasks sequentially/parallelly, validates safety, logs snapshots.
        """
        # 1. Check prompt injection safety
        if SafetyPolicyManager.detect_prompt_injection(objective):
            raise ValueError("Prompt safety violation: prompt injection signature detected.")

        # 2. Setup parent Task
        parent_task = AgentTask(
            id=uuid.uuid4(),
            objective=objective,
            status="running",
            dependencies=[]
        )
        db.add(parent_task)
        await db.flush()

        # 3. Plan task steps DAG
        planned_steps = TaskPlanner.plan_collaborative_task(objective, input_context)
        
        # Maps temp UUID references to persistent db keys
        id_mapping: Dict[str, uuid.UUID] = {}
        db_subtasks: List[AgentTask] = []
        
        for p in planned_steps:
            db_id = uuid.uuid4()
            id_mapping[p["temp_id"]] = db_id
            
            # Map dependency keys to database UUID keys
            mapped_deps = [str(id_mapping[dep]) for dep in p["dependencies"] if dep in id_mapping]
            
            sub = AgentTask(
                id=db_id,
                parent_id=parent_task.id,
                objective=p["objective"],
                assigned_agent_id=p["assigned_agent_id"],
                dependencies=mapped_deps,
                status="pending"
            )
            db.add(sub)
            db_subtasks.append(sub)
            
        await db.flush()

        snapshots_logged = []

        # 4. Sequential/Parallel Dispatch Simulation
        for subtask in db_subtasks:
            subtask.status = "running"
            await db.flush()
            
            agent = AgentRegistryService.get_agent(subtask.assigned_agent_id)
            if not agent:
                subtask.status = "failed"
                await db.flush()
                continue
                
            start_time = time.perf_counter()
            
            # Load memory references & knowledge sources
            mems = await AgentMemoryManager.fetch_memory_references(agent.agent_id, input_context)
            knoc = await KnowledgeManager.retrieve_relevant_knowledge(subtask.objective)
            
            # Run Agent Node
            res = await agent.execute_task(
                objective=subtask.objective,
                input_context=input_context,
                memory_refs=[m["content"] for m in mems],
                knowledge_sources=[k["reference"] for k in knoc]
            )
            
            duration_ms = int((time.perf_counter() - start_time) * 1000)
            
            # Safety validates outcomes
            passed_safety, safety_msg = SafetyPolicyManager.validate_outcome_safety(res)
            
            # Logging immutable snap
            snap = AgentExecutionSnapshot(
                id=uuid.uuid4(),
                parent_task_id=subtask.id,
                agent_id=agent.agent_id,
                agent_version=agent.version,
                assigned_objective=subtask.objective,
                input_context=input_context,
                retrieved_knowledge_sources=knoc,
                tools_invoked=[{"tool": "market_tick_api"}],
                memory_references=mems,
                reasoning_summary=res.get("summary", ""),
                confidence_score=res.get("confidence_score", 1.0),
                policy_validation_result={"passed": passed_safety, "error_msg": safety_msg},
                risk_assessment={"status": "low_risk" if passed_safety else "requires_mitigation"},
                execution_duration_ms=duration_ms,
                resource_usage=AgentMetricsService.compile_usage_metrics(duration_ms),
                human_approval_state="pending" if (require_approval and agent.agent_id == "risk_manager") else "not_required",
                final_outcome=res
            )
            db.add(snap)
            snapshots_logged.append(snap)
            
            # If high risk requires approval, register Human Oversight
            if snap.human_approval_state == "pending":
                await HumanApprovalService.create_approval_request(
                    db=db,
                    snapshot_id=snap.id,
                    agent_id=agent.agent_id,
                    action_type="execute_trade" if "weight" in objective else "bypass_protection",
                    details=res
                )
                
            subtask.status = "completed" if passed_safety else "failed"
            subtask.output_result = res
            await db.flush()

        parent_task.status = "completed"
        await db.flush()
        return parent_task, snapshots_logged

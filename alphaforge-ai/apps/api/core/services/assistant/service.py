import logging
import time
from typing import Dict, Any, List, Optional, AsyncIterator

from core.services.assistant.models import ResearchContextPackage, ExplainabilityReport, AssistantMessage
from core.services.assistant.context import research_context_service
from core.services.assistant.composer import ResponseComposer
from core.services.assistant.explainability import ExplainabilityManager

logger = logging.getLogger(__name__)

class ResearchAssistantService:
    """
    ResearchAssistantService coordinating the entire grounded research pipeline:
    Intent Classification -> Context Package Building -> Evidence Analysis -> LLM Generation -> Explainability Indexing.
    """

    @classmethod
    async def process_query(
        cls, 
        query: str, 
        workspace_id: str,
        active_instruments: List[str] = None
    ) -> Dict[str, Any]:
        """
        Processes a researcher query synchronously, returning the response content
        as well as the grounded context package and explainability report.
        """
        t0 = time.time()
        
        # 1-3. Intent Classification, Evidence Collection, Conflict & Context synthesis
        context_package = research_context_service.reconstruct_context(
            query=query,
            workspace_id=workspace_id,
            active_instruments=active_instruments
        )

        # 4. Generate grounded Response content (LLM or deterministic offline backup)
        response_content = await ResponseComposer.generate_response(context_package, stream=False)

        # 5. Extract Explainability report (sources, support factors, known limitations)
        report = ExplainabilityManager.generate_report(context_package)

        duration_ms = (time.time() - t0) * 1000.0
        logger.info(f"Research Assistant query processed in {duration_ms:.1f}ms (Context: {context_package.context_id})")

        return {
            "response": response_content,
            "context": context_package,
            "explainability": report,
            "latency_ms": duration_ms
        }

    @classmethod
    async def process_query_stream(
        cls,
        query: str, 
        workspace_id: str,
        active_instruments: List[str] = None
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Streams response tokens incrementally, yielding chunks including intermediate steps:
        - 1. detected_intent & context_package
        - 2. stream tokens
        - 3. final explainability report
        """
        # Step A: Synthesize context package first (fast database indexes check)
        context_package = research_context_service.reconstruct_context(
            query=query,
            workspace_id=workspace_id,
            active_instruments=active_instruments
        )
        
        # Yield metadata snapshot first for UI indicators
        yield {
            "type": "metadata",
            "context_id": context_package.context_id,
            "detected_intent": context_package.detected_intent,
            "workspace_id": context_package.workspace_id,
            "instruments": context_package.instruments,
            "timeframes": context_package.timeframes,
            "confidence": context_package.confidence
        }

        # Step B: Stream LLM text response tokens
        token_stream = await ResponseComposer.generate_response(context_package, stream=True)
        async for token in token_stream:
            yield {
                "type": "token",
                "content": token
            }

        # Step C: Stream final explainability report
        report = ExplainabilityManager.generate_report(context_package)
        yield {
            "type": "explainability",
            "report": report
        }

# Instantiate global service runner
research_assistant_service = ResearchAssistantService()

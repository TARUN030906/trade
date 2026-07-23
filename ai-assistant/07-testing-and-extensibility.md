# AI Research Assistant — Testing Strategy

> Pytest assistant intent router, citations checklist verifications, and custom roles extenders.

---

## 1. Automated Integration & Testing

The session routing rules, role selectors, and output citation verifiers are validated using our pytest suite.

### 1.1 Intent Routing Verification

```python
import pytest
from src.reasoning.orchestrator import ReasoningOrchestrator

def test_intent_routing_specialist_allocation():
    """
    Given a user question about portfolio drawdowns
    When evaluated by the ReasoningOrchestrator
    Then the query must be routed to the PORTFOLIO_ANALYST role.
    """
    orchestrator = ReasoningOrchestrator()
    
    # User query
    user_query = "Why did my portfolio value drop by 2% today?"
    
    # Route query
    allocated_role, system_prompt = orchestrator.route_intent(user_query)
    
    assert allocated_role == "PORTFOLIO_ANALYST"
    assert "portfolio" in system_prompt.lower()
```

### 1.2 Citation Completeness Verification

```python
import pytest
from src.explainability.citation_generator import CitationVerifier

def test_citation_verifier_evidence_linkages():
    """
    Given an assistant response claiming "RSI is oversold"
    When validated by the CitationVerifier against the compiled evidence data
    Then the response must contain a valid citation to the technical engine.
    """
    verifier = CitationVerifier()
    
    # Reference response and evidence context
    mock_response = "NIFTY RSI is oversold at 28.5 [TechnicalEngine: 2026-07-18T16:00:00Z]"
    mock_evidence = {
        "technical_summary": "RSI at 28.5 (Oversold)"
    }
    
    # Validate response
    is_valid, errors = verifier.verify_citations(mock_response, mock_evidence)
    
    assert is_valid is True
    assert len(errors) == 0
```

---

## 2. Platform Extensibility

To register a new specialist analyst role or adding new retrieval adapters:
1. **Define User Role Prompt**: Register prompts configurations in `config/prompts.py`.
2. **Expose Intent Keywords mappings**: In `src/reasoning/orchestrator.py`, map intent keywords to route queries to the new role.
3. **Register Retrieval Adapters**: Inherit from `BaseSearchAdapter` in `src/retrieval/search_adapter.py` to add new custom context sources.

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ResearchContextPackage(BaseModel):
    """
    Reusable domain model containing curated platform evidence, to prevent
    unrestricted direct database query access for the LLM.
    """
    context_id: str
    query: str
    detected_intent: str
    workspace_id: str
    instruments: List[str] = Field(default_factory=list)
    timeframes: List[str] = Field(default_factory=list)
    supporting_evidence: Dict[str, Any] = Field(default_factory=dict)
    conflicting_evidence: Dict[str, Any] = Field(default_factory=dict)
    related_market_events: List[Dict[str, Any]] = Field(default_factory=list)
    related_strategies: List[Dict[str, Any]] = Field(default_factory=list)
    related_portfolio_snapshots: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = 1.0 # Calculated using evidence agreements
    context_freshness: float = 1.0
    retrieval_metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float


class ExplainabilityReport(BaseModel):
    """
    Explainability report showing reference sources, limitations, and confidence indices.
    """
    context_id: str
    detected_intent: str
    supporting_factors: List[str] = Field(default_factory=list)
    conflicting_factors: List[str] = Field(default_factory=list)
    confidence_score: float
    known_limitations: List[str] = Field(default_factory=list)
    referenced_modules: List[str] = Field(default_factory=list)
    timestamp: float


class AssistantMessage(BaseModel):
    """
    A single conversation turn in chat session memory bounds.
    """
    role: str # 'user' or 'assistant'
    content: str
    timestamp: float
    context_id: Optional[str] = None # Optional reference link to the ResearchContextPackage


class Conversation(BaseModel):
    """
    User chat conversation log data.
    """
    id: str
    title: str
    messages: List[AssistantMessage] = Field(default_factory=list)
    updated_at: float

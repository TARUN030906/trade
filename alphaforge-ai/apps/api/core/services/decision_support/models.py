from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class EvidenceType(str, Enum):
    TREND = "TREND"
    MOMENTUM = "MOMENTUM"
    VOLATILITY = "VOLATILITY"
    PATTERN = "PATTERN"
    MARKET_STRUCTURE = "MARKET_STRUCTURE"
    VOLUME = "VOLUME"
    LIQUIDITY = "LIQUIDITY"
    OPTIONS = "OPTIONS"
    NEWS = "NEWS"
    RISK = "RISK"

class SignalDirection(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"

class EvidenceObject(BaseModel):
    source_module: str = Field(..., description="E.g., TECHNICAL_ANALYSIS, PATTERNS, NEWS")
    evidence_type: EvidenceType
    instrument: str
    timeframe: str
    signal_direction: SignalDirection = SignalDirection.NEUTRAL
    strength: float = Field(0.0, ge=0.0, le=1.0)
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    timestamp: str
    supporting_metadata: Dict[str, Any] = Field(default_factory=dict)

class ConflictReport(BaseModel):
    conflict_summary: str
    dominant_evidence: List[str] = Field(default_factory=list)
    supporting_evidence: List[str] = Field(default_factory=list)
    contradicting_evidence: List[str] = Field(default_factory=list)

class ConfidenceReport(BaseModel):
    overall_confidence: float = Field(..., ge=0.0, le=1.0)
    evidence_quality: float = Field(..., ge=0.0, le=1.0)
    data_completeness: float = Field(..., ge=0.0, le=1.0)
    agreement_score: float = Field(..., ge=0.0, le=1.0)
    historical_reliability: float = Field(..., ge=0.0, le=1.0)
    uncertainty_score: float = Field(..., ge=0.0, le=1.0)

class ExplainabilityReport(BaseModel):
    evidence_used: List[str] = Field(default_factory=list)
    confidence_reason: str
    contributing_modules: List[str] = Field(default_factory=list)
    disagreeing_modules: List[str] = Field(default_factory=list)
    known_limitations: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    timestamp: str

class DecisionReport(BaseModel):
    id: Optional[str] = None
    symbol: str
    timeframe: str
    timestamp: str
    market_summary: str
    trend_summary: str
    strength_summary: str
    risk_summary: str
    supporting_factors: List[str] = Field(default_factory=list)
    conflicting_factors: List[str] = Field(default_factory=list)
    key_levels: Dict[str, float] = Field(default_factory=dict)
    evidence_timeline: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: ConfidenceReport
    explainability: ExplainabilityReport
    conflicts: ConflictReport
    raw_evidence: List[EvidenceObject] = Field(default_factory=list)
    limitations: List[str] = Field(default_factory=list)

class HistoricalEvaluationStats(BaseModel):
    total_decisions: int = 0
    consistent_decisions_pct: float = 0.0
    average_confidence: float = 0.0
    outcome_accuracy_pct: float = 0.0

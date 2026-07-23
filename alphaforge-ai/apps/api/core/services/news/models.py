from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class EventStatus(str, Enum):
    BREAKING = "BREAKING"
    DEVELOPING = "DEVELOPING"
    RESOLVED = "RESOLVED"
    HISTORICAL = "HISTORICAL"

class EventType(str, Enum):
    EARNINGS = "EARNINGS"
    DIVIDENDS = "DIVIDENDS"
    CORPORATE_ACTIONS = "CORPORATE_ACTIONS"
    MANAGEMENT_CHANGES = "MANAGEMENT_CHANGES"
    REGULATORY_EVENTS = "REGULATORY_EVENTS"
    MACROECONOMIC = "MACROECONOMIC"
    GEOPOLITICAL = "GEOPOLITICAL"
    MARKET_WIDE = "MARKET_WIDE"

class NormalizedArticle(BaseModel):
    id: str
    headline: str
    body: str
    author: Optional[str] = None
    publisher: str
    publication_time: str
    language: str = "en"
    source: str
    tags: List[str] = Field(default_factory=list)
    entities: Dict[str, List[str]] = Field(default_factory=dict, description="E.g., {'COMPANIES': ['TCS', 'INFY'], '経済指標': ['GDP']}")

class SentimentMetrics(BaseModel):
    overall_sentiment: float = Field(..., ge=-1.0, le=1.0)
    neutrality_score: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    entity_sentiment: Dict[str, float] = Field(default_factory=dict)
    sector_sentiment: Dict[str, float] = Field(default_factory=dict)

class ImpactMetrics(BaseModel):
    affected_symbols: List[str] = Field(default_factory=list)
    affected_sectors: List[str] = Field(default_factory=list)
    importance: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    urgency_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH, CRITICAL
    time_sensitivity: str = "MEDIUM"

class MarketEvent(BaseModel):
    event_id: str
    event_type: EventType
    title: str
    summary: str
    status: EventStatus = EventStatus.BREAKING
    timeline: List[Dict[str, Any]] = Field(default_factory=list, description="List of events by time")
    linked_articles: List[NormalizedArticle] = Field(default_factory=list)
    related_companies: List[str] = Field(default_factory=list)
    related_sectors: List[str] = Field(default_factory=list)
    related_instruments: List[str] = Field(default_factory=list)
    sentiment_evolution: List[Dict[str, Any]] = Field(default_factory=list)
    impact_assessment: ImpactMetrics
    confidence: float = Field(..., ge=0.0, le=1.0)
    evidence_sources: List[str] = Field(default_factory=list)

from enum import Enum
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
import time
import uuid

class AlertPriority(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"

class AlertStatus(str, Enum):
    CREATED = "CREATED"
    TRIGGERED = "TRIGGERED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    SNOOZED = "SNOOZED"
    RESOLVED = "RESOLVED"
    EXPIRED = "EXPIRED"
    ARCHIVED = "ARCHIVED"

class ConditionEvaluationStatus(str, Enum):
    EVALUATED = "EVALUATED"
    TRIGGERED = "TRIGGERED"
    FAILED = "FAILED"

class ConditionEvaluationResult(BaseModel):
    evaluation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    rule_id: str
    rule_version: str = "1.0.0"
    instruments: List[str]
    timeframes: List[str]
    status: ConditionEvaluationStatus
    triggered_conditions: List[str] = Field(default_factory=list)
    supporting_evidence: Dict[str, Any] = Field(default_factory=dict)
    conflicting_evidence: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0
    priority: AlertPriority = AlertPriority.MEDIUM
    timestamp: float = Field(default_factory=time.time)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class AlertConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    expression: str
    priority: AlertPriority = AlertPriority.MEDIUM
    channels: List[str] = Field(default_factory=lambda: ["IN_APP"]) # IN_APP, DESKTOP, EMAIL, SMS, PUSH, WEBHOOK
    snooze_seconds: int = 300
    status: AlertStatus = AlertStatus.CREATED
    created_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)

class AlertOccurrence(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    alert_config_id: str
    evaluation_result: ConditionEvaluationResult
    triggered_at: float = Field(default_factory=time.time)
    acknowledged_at: Optional[float] = None
    resolved_at: Optional[float] = None
    snooze_until: Optional[float] = None
    status: AlertStatus = AlertStatus.TRIGGERED

class ScreenerTemplate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    rules: List[str]
    watchlist_id: Optional[str] = None
    instruments: List[str] = Field(default_factory=list)
    timeframes: List[str] = Field(default_factory=lambda: ["1d"])
    parameters: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class MarketRegimeType(str, Enum):
    STRONG_UPTREND = "STRONG_UPTREND"
    WEAK_UPTREND = "WEAK_UPTREND"
    STRONG_DOWNTREND = "STRONG_DOWNTREND"
    WEAK_DOWNTREND = "WEAK_DOWNTREND"
    SIDEWAYS = "SIDEWAYS"
    RANGE_BOUND = "RANGE_BOUND"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    LOW_VOLATILITY = "LOW_VOLATILITY"
    BREAKOUT_PHASE = "BREAKOUT_PHASE"
    BREAKDOWN_PHASE = "BREAKDOWN_PHASE"
    ACCUMULATION = "ACCUMULATION"
    DISTRIBUTION = "DISTRIBUTION"
    RECOVERY = "RECOVERY"
    CORRECTION = "CORRECTION"
    RISK_ON = "RISK_ON"
    RISK_OFF = "RISK_OFF"
    NEUTRAL = "NEUTRAL"

class TransitionState(str, Enum):
    TREND_ACCELERATION = "TREND_ACCELERATION"
    TREND_WEAKENING = "TREND_WEAKENING"
    RANGE_TO_TREND = "RANGE_TO_TREND"
    TREND_TO_RANGE = "TREND_TO_RANGE"
    VOLATILITY_EXPANSION = "VOLATILITY_EXPANSION"
    VOLATILITY_COMPRESSION = "VOLATILITY_COMPRESSION"
    MOMENTUM_SHIFT = "MOMENTUM_SHIFT"
    RISK_REGIME_CHANGE = "RISK_REGIME_CHANGE"
    STABLE = "STABLE"

class RegimeSnapshot(BaseModel):
    instrument: str
    timeframe: str
    current_regime: MarketRegimeType
    confidence: float = Field(..., ge=0.0, le=1.0)
    supporting_evidence: List[str] = Field(default_factory=list)
    conflicting_evidence: List[str] = Field(default_factory=list)
    transition_state: TransitionState = TransitionState.STABLE
    regime_start_time: str
    last_update_time: str
    feature_summary: Dict[str, float] = Field(default_factory=dict)
    historical_context: Optional[Dict[str, Any]] = None

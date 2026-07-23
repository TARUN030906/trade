from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from enum import Enum
import pandas as pd

class PatternType(str, Enum):
    CANDLESTICK = "candlestick"
    CHART = "chart"
    STRUCTURE = "structure"
    BREAKOUT = "breakout"

class DetectedPattern(BaseModel):
    id: str  # Unique hash or symbol:timeframe:pattern:index
    symbol: str
    timeframe: str
    pattern_name: str
    pattern_type: PatternType
    start_index: int
    end_index: int
    start_time: str
    end_time: str
    confidence_score: float = 0.0
    strength_score: float = 0.0
    quality_score: float = 0.0
    completion_pct: float = 0.0
    risk_notes: List[str] = []
    points: List[Dict[str, Any]] = []  # Coordinates like [{"index": 450, "price": 102.5}] for drawing overlay shapes
    meta: Dict[str, Any] = {}

class PatternScore(BaseModel):
    confidence: float
    strength: float
    quality: float
    completion: float
    risk_notes: List[str]

class PatternPlugin:
    """
    Standard interface for custom technical pattern recognition plugins.
    """
    def __init__(self, name: str, pattern_type: PatternType):
        self.name = name
        self.pattern_type = pattern_type

    def detect(self, df: pd.DataFrame, ta: Dict[str, Any]) -> List[DetectedPattern]:
        """
        Scan a Pandas DataFrame (OHLC) combined with indicator values (ta)
        to identify occurrences of this pattern.
        """
        raise NotImplementedError

    def validate(self, pattern: DetectedPattern, df: pd.DataFrame, ta: Dict[str, Any]) -> bool:
        """
        Validate pattern signals using volume, volatility or momentum check rules.
        """
        return True

    def score(self, pattern: DetectedPattern, df: pd.DataFrame, ta: Dict[str, Any]) -> PatternScore:
        """
        Generates Quality, Strength, and confidence attributes.
        """
        return PatternScore(
            confidence=0.5,
            strength=0.5,
            quality=0.5,
            completion=100.0,
            risk_notes=[]
        )

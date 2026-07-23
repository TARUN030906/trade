import sys
import os
import pytest
import pandas as pd
from datetime import datetime

# Adjust import paths
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api")))

from core.services.decision_support.models import EvidenceObject, EvidenceType, SignalDirection
from core.services.decision_support.weighting import weighting_engine
from core.services.decision_support.conflict import conflict_resolution_engine
from core.services.decision_support.confidence import confidence_engine
from core.services.decision_support.explainability import explainability_engine
from core.services.decision_support.historical import historical_evaluation_engine

def test_evidence_object_weighting():
    t_str = datetime.utcnow().isoformat()
    ev = EvidenceObject(
        source_module="TECHNICAL_ANALYSIS",
        evidence_type=EvidenceType.TREND,
        instrument="BTCUSDT",
        timeframe="1d",
        signal_direction=SignalDirection.BULLISH,
        strength=0.9,
        confidence=0.8,
        timestamp=t_str
    )
    
    # Base weight for TECHNICAL_ANALYSIS list is 0.75, timeframe "1d" multiplier is 1.10, confidence is 0.8
    # 0.75 * 1.10 * 0.8 = 0.66
    effective_w = weighting_engine.get_effective_weight(ev)
    assert round(effective_w, 2) == 0.66

def test_conflict_resolution_engine():
    t_str = datetime.utcnow().isoformat()
    
    # Construct conflicting evidence lists (Bullish trend, but news is bearish)
    ev_trend = EvidenceObject(
        source_module="TECHNICAL_ANALYSIS",
        evidence_type=EvidenceType.TREND,
        instrument="BTCUSDT",
        timeframe="1h",
        signal_direction=SignalDirection.BULLISH,
        strength=0.8,
        confidence=0.9,  # high confidence
        timestamp=t_str
    )
    
    ev_news = EvidenceObject(
        source_module="NEWS_INTELLIGENCE",
        evidence_type=EvidenceType.NEWS,
        instrument="BTCUSDT",
        timeframe="1h",
        signal_direction=SignalDirection.BEARISH,
        strength=0.7,
        confidence=0.6,  # lower confidence
        timestamp=t_str
    )
    
    report = conflict_resolution_engine.resolve_conflicts([ev_trend, ev_news])
    
    # Assert Bullish direction dominates (has higher reputation weight * confidence)
    assert "BULLISH" in report.conflict_summary
    assert any("TECHNICAL_ANALYSIS" in dev for dev in report.dominant_evidence)
    assert len(report.contradicting_evidence) > 0

def test_confidence_calculations():
    t_str = datetime.utcnow().isoformat()
    
    # Construct aligned evidence objects (all bullish, high completeness)
    ev1 = EvidenceObject(source_module="TECHNICAL_ANALYSIS", evidence_type=EvidenceType.TREND, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.8, confidence=0.8, timestamp=t_str)
    ev2 = EvidenceObject(source_module="PATTERN_RECOGNITION", evidence_type=EvidenceType.PATTERN, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.7, confidence=0.9, timestamp=t_str)
    ev3 = EvidenceObject(source_module="NEWS_INTELLIGENCE", evidence_type=EvidenceType.NEWS, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.6, confidence=0.7, timestamp=t_str)
    ev4 = EvidenceObject(source_module="OPTIONS_ANALYTICS", evidence_type=EvidenceType.OPTIONS, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.5, confidence=0.8, timestamp=t_str)
    ev5 = EvidenceObject(source_module="RISK_ENGINE", evidence_type=EvidenceType.RISK, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.8, confidence=0.9, timestamp=t_str)

    report = confidence_engine.calculate_confidence([ev1, ev2, ev3, ev4, ev5])
    
    assert report.data_completeness == 1.0  # 5/5 unique modules
    assert report.agreement_score == 1.0     # All point to BULLISH
    assert report.overall_confidence > 0.70

def test_explainability_generation():
    t_str = datetime.utcnow().isoformat()
    ev1 = EvidenceObject(source_module="TECHNICAL_ANALYSIS", evidence_type=EvidenceType.TREND, instrument="BTC", timeframe="1h", signal_direction=SignalDirection.BULLISH, strength=0.8, confidence=0.8, timestamp=t_str)
    
    conf = confidence_engine.calculate_confidence([ev1])
    explain = explainability_engine.generate_explanations([ev1], conf, SignalDirection.BULLISH)
    
    assert "TECHNICAL_ANALYSIS" in explain.contributing_modules
    assert len(explain.missing_information) > 0  # Others like News, Options are missing

def test_historical_persistence():
    from core.services.decision_support.models import DecisionReport, ConfidenceReport, ExplainabilityReport, ConflictReport
    
    rep = DecisionReport(
        symbol="ETHUSDT",
        timeframe="15m",
        timestamp=datetime.utcnow().isoformat(),
        market_summary="ETH is bullish.",
        trend_summary="Bullish trend.",
        strength_summary="High agreement.",
        risk_summary="Low risk.",
        confidence=ConfidenceReport(overall_confidence=0.82, evidence_quality=0.8, data_completeness=0.8, agreement_score=1.0, historical_reliability=0.75, uncertainty_score=0.2),
        explainability=ExplainabilityReport(confidence_reason="Aligned markers", timestamp=datetime.utcnow().isoformat()),
        conflicts=ConflictReport(conflict_summary="Balanced")
    )
    
    # Flush current history registry and log report
    dec_id = historical_evaluation_engine.log_decision(rep)
    assert dec_id is not None
    
    history = historical_evaluation_engine.get_history("ETHUSDT", limit=5)
    assert len(history) > 0
    assert history[0]["symbol"] == "ETHUSDT"
    
    stats = historical_evaluation_engine.get_evaluation_stats()
    assert stats.total_decisions > 0

import os
os.environ["TESTING"] = "true"

import pytest
import asyncio
from fastapi.testclient import TestClient

from apps.api.main import app
from core.services.assistant.intent import IntentClassifier
from core.services.assistant.evidence import EvidenceCollector
from core.services.assistant.conflict import ConflictAnalyzer
from core.services.assistant.builder import ContextBuilder
from core.services.assistant.explainability import ExplainabilityManager
from core.services.assistant.composer import ResponseComposer
from core.services.assistant.service import research_assistant_service
from core.services.assistant.memory import conversation_memory
from core.services.assistant.cache import knowledge_cache

client = TestClient(app)

def test_intent_classification():
    # Platform Help intent
    intent, conf, insts, tfs = IntentClassifier.classify("how do I change my settings?")
    assert intent == "General Platform Questions"
    
    # Portfolio Review intent
    intent, conf, insts, tfs = IntentClassifier.classify("show my current portfolio holdings and balance")
    assert intent == "Portfolio Review"
    
    # News intent containing tickers
    intent, conf, insts, tfs = IntentClassifier.classify("Get latest news sentiment details for RELIANCE and TSLA")
    assert intent == "News Summary"
    assert "RELIANCE" in insts
    assert "TSLA" in insts

def test_evidence_collection():
    supporting, conflicting = EvidenceCollector.collect_evidence(
        instruments=["NIFTY"],
        timeframes=["1d"],
        intent="Market Summary",
        workspace_id="test_workspace"
    )
    assert "market_data" in supporting
    assert "technical_analysis" in supporting
    assert "portfolio" in supporting
    assert supporting["market_data"]["symbol"] == "NIFTY"

def test_conflict_analysis():
    # Case A: aligned positive news and technicals
    supporting = {
        "market_regime": {"current_regime": "BULLISH_EXPANSION", "confidence": 0.8},
        "technical_analysis": {"rsi_14": 65.0, "macd": {"histogram": 1.5}},
        "news": {"average_sentiment": 0.4, "articles": []}
    }
    conflicting = {}
    
    confidence, s_factors, c_factors = ConflictAnalyzer.analyze_conflicts(supporting, conflicting)
    assert confidence > 0.7
    assert len(s_factors) > 0
    assert len(c_factors) == 0

    # Case B: contradiction - negative news, bullish technicals
    supporting["news"]["average_sentiment"] = -0.6
    confidence_conflict, s_factors_c, c_factors_c = ConflictAnalyzer.analyze_conflicts(supporting, conflicting)
    assert confidence_conflict < confidence
    assert len(c_factors_c) > 0
    assert "technical_analysis" not in c_factors_c # explicit list key

def test_context_builder_and_explainability():
    supporting = {
        "market_data": {"symbol": "NIFTY", "spot_price": 18500.0},
        "technical_analysis": {"rsi_14": 65.0, "macd": {"histogram": 1.5}},
        "news": {"average_sentiment": 0.4, "articles": [{"title": "Good earnings report", "sentiment": 0.8, "timestamp": "2026-07-21"}]},
        "portfolio": {"cash_balance": 100000.0, "total_market_value": 0.0}
    }
    conflicting = {"news": {"headline_risk": "Regulatory headwinds"}}
    
    pkg = ContextBuilder.build_context_package(
        query="NIFTY status index",
        detected_intent="Instrument Analysis",
        workspace_id="test_ws",
        instruments=["NIFTY"],
        timeframes=["1d"],
        supporting_evidence=supporting,
        conflicting_evidence=conflicting,
        confidence=0.85
    )
    
    assert pkg.workspace_id == "test_ws"
    assert pkg.confidence == 0.85
    
    report = ExplainabilityManager.generate_report(pkg)
    assert report.context_id == pkg.context_id
    assert report.confidence_score == 0.85
    assert len(report.known_limitations) > 0
    assert any("delayed" in lim.lower() for lim in report.known_limitations)

@pytest.mark.asyncio
async def test_assistant_process_query():
    # Execute query workflow synchronously via service orchestrator
    result = await research_assistant_service.process_query(
        query="What is NIFTY status?",
        workspace_id="test_ws",
        active_instruments=["NIFTY"]
    )
    assert "response" in result
    assert "context" in result
    assert "explainability" in result
    assert result["context"].detected_intent in ["Instrument Analysis", "Market Summary"]

def test_api_endpoints():
    workspace_id = "test_workspace_endpoint"
    
    # 1. Post a chat query request
    payload = {
        "query": "Check my portfolio balance holdings status",
        "workspace_id": workspace_id,
        "active_instruments": ["AAPL"]
    }
    response = client.post("/assistant/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert "response" in data
    assert "context" in data
    assert "explainability" in data
    
    conversation_id = data["conversation_id"]
    context_id = data["context"]["context_id"]

    # 2. Retrieve workspace conversation history threads list
    list_resp = client.get(f"/assistant/conversations?workspace_id={workspace_id}")
    assert list_resp.status_code == 200
    threads = list_resp.json()
    assert any(t["conversation_id"] == conversation_id for t in threads)

    # 3. Retrieve conversation history details thread
    detail_resp = client.get(f"/assistant/conversations/{conversation_id}?workspace_id={workspace_id}")
    assert detail_resp.status_code == 200
    conv = detail_resp.json()
    assert len(conv["messages"]) >= 2 # User and Assistant message turns

    # 4. Inquire audit context detail package
    ctx_resp = client.get(f"/assistant/context/{context_id}")
    assert ctx_resp.status_code == 200
    ctx_data = ctx_resp.json()
    assert ctx_data["context_id"] == context_id

    # 5. Delete thread
    del_resp = client.delete(f"/assistant/conversations/{conversation_id}?workspace_id={workspace_id}")
    assert del_resp.status_code == 200
    
    # Verify thread clean
    check_resp = client.get(f"/assistant/conversations/{conversation_id}?workspace_id={workspace_id}")
    assert check_resp.status_code == 404

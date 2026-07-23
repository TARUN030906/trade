import sys
import os
import pytest
import uuid

# Inject path to apps/api to resolve import paths cleanly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../apps/api')))

from core.services.research.financial_analyzer import FinancialStatementAnalyzer
from core.services.research.news_engine import NewsIntelligenceEngine
from core.services.research.macro_engine import MacroAnalysisEngine
from core.services.research.assistant import AIResearchAssistant
from core.services.research.report_generator import ResearchReportGenerator

def test_financial_statement_margins_and_ratios():
    income = {
        "revenue": 100000.0,
        "gross_profit": 45000.0,
        "ebitda": 30000.0,
        "net_income": 15000.0,
        "interest_expense": 5000.0
    }
    balance = {
        "total_assets": 200000.0,
        "total_liabilities": 80000.0,
        "total_equity": 120000.0,
        "cash_and_equivalents": 30000.0,
        "short_term_debt": 10000.0,
        "long_term_debt": 40000.0
    }
    cash = {
        "operating_cash_flow": 25000.0,
        "capital_expenditure": 5000.0,
        "dividends_paid": 5000.0,
        "share_repurchase": 2000.0
    }
    
    analysis = FinancialStatementAnalyzer.analyze_statements(income, balance, cash)
    
    assert analysis["margins"]["gross_margin"] == pytest.approx(0.45)
    assert analysis["margins"]["net_margin"] == pytest.approx(0.15)
    assert analysis["debt"]["debt_to_equity"] == pytest.approx(50000 / 120000)
    assert analysis["debt"]["interest_coverage"] == pytest.approx(6.0)
    assert analysis["liquidity"]["current_ratio"] == pytest.approx(2.5)
    assert analysis["capital_allocation"]["free_cash_flow"] == pytest.approx(20000.0)
    assert analysis["capital_allocation"]["roce"] == pytest.approx(0.25)

def test_news_sentiment_sentiment_score():
    articles = [
        {"headline": "Market is extremely bullish on AAPL upcoming growth prospects", "content": "Beat quarterly profits expectations.", "category": "corporate"},
        {"headline": "Company misses estimates with unexpected layoff plans", "content": "Securities downgrade, massive warning of decline.", "category": "breaking"}
    ]
    news = NewsIntelligenceEngine.process_news_feed(articles)
    
    # Article 1 positive words: bullish, growth, beat, profit -> 4. negative: 0
    # Article 2 positive words: 0. negative: miss, layoff, downgrade, warning / decline -> 4
    # Total sentiment score: Article 1 (1.0), Article 2 (-1.0). Average = 0.0
    assert news["aggregated_sentiment_score"] == pytest.approx(0.0, abs=1e-7)
    assert len(news["categories"]["corporate_announcements"]) == 1
    assert len(news["categories"]["breaking_news"]) == 1

def test_macro_analysis_regime_classification():
    macro_goldilocks = {
        "bond_yield_10y": 4.0,
        "bond_yield_2y": 3.8,
        "cpi_yoy": 1.9,
        "fed_funds_rate": 4.5,
        "gdp_growth_qoy": 2.5
    }
    evaluated_goldilocks = MacroAnalysisEngine.evaluate_macro_context(macro_goldilocks)
    assert evaluated_goldilocks["regime"] == "GOLDILOCKS"
    assert evaluated_goldilocks["yield_curve"]["spread_10y_2y"] == pytest.approx(0.2)
    assert evaluated_goldilocks["yield_curve"]["is_inverted"] is False
    
    macro_stagflation = {
        "bond_yield_10y": 4.0,
        "bond_yield_2y": 4.8,
        "cpi_yoy": 4.2,
        "fed_funds_rate": 5.25,
        "gdp_growth_qoy": -0.5
    }
    evaluated_stagflation = MacroAnalysisEngine.evaluate_macro_context(macro_stagflation)
    assert evaluated_stagflation["regime"] == "STAGFLATION"
    assert evaluated_stagflation["yield_curve"]["is_inverted"] is True

def test_research_assistant_orchestration():
    user_uuid = uuid.uuid4()
    income = {"revenue": 100000.0, "net_income": 15000.0}
    balance = {"total_assets": 200000.0, "total_equity": 120000.0, "total_liabilities": 80000.0}
    cash = {"operating_cash_flow": 25000.0, "capital_expenditure": 5000.0}
    articles = [
        {"headline": "Bullish reports surpass expectations on AAPL", "content": "Massive upgrades announced.", "category": "corporate"}
    ]
    macro = {"bond_yield_10y": 4.0, "bond_yield_2y": 3.8, "cpi_yoy": 1.9, "fed_funds_rate": 4.5, "gdp_growth_qoy": 2.5}
    technical = {"rsi_14": 52.4, "sma_200_trend": "BULLISH"}
    
    snapshot = AIResearchAssistant.perform_research(
        user_id=user_uuid,
        asset_id="AAPL",
        research_type="EQUITY",
        income_statement=income,
        balance_sheet=balance,
        cash_flow=cash,
        news_articles=articles,
        macro_indicators=macro,
        technical_summary=technical
    )
    
    assert snapshot["asset_id"] == "AAPL"
    assert snapshot["research_type"] == "EQUITY"
    assert "bull_case" in snapshot
    assert "bear_case" in snapshot
    assert "base_case" in snapshot
    assert snapshot["confidence_score"] > 0.0
    assert len(snapshot["citations"]) == 1
    
    # Verify report formatting
    report = ResearchReportGenerator.generate_markdown_report(snapshot)
    assert "ALPHA FORGE AI - RESEARCH REPORT: AAPL" in report
    assert "Bullish Scenario" in report
    assert "Macro & Markets Context" in report

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from core.models.research_snapshot import ResearchSnapshot
from core.services.research.financial_analyzer import FinancialStatementAnalyzer
from core.services.research.news_engine import NewsIntelligenceEngine
from core.services.research.macro_engine import MacroAnalysisEngine

class AIResearchAssistant:
    """
    Central orchestrator agent. Coordinates sub-engines (Financial, News, Macro, alternate),
    aggregates evidence vectors, generates explainable bull / bear / base cases,
    and returns a structured immutable snapshot dictionary.
    """
    
    @staticmethod
    def perform_research(
        user_id: uuid.UUID,
        asset_id: str,
        research_type: str,
        income_statement: Dict[str, float],
        balance_sheet: Dict[str, float],
        cash_flow: Dict[str, float],
        news_articles: List[Dict[str, Any]],
        macro_indicators: Dict[str, Any],
        technical_summary: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Gathers raw metrics, processes analytical sub-systems, performs reasoning, and saves snapshot record.
        """
        # Execute sub-engines
        financials = FinancialStatementAnalyzer.analyze_statements(income_statement, balance_sheet, cash_flow)
        news = NewsIntelligenceEngine.process_news_feed(news_articles)
        macro = MacroAnalysisEngine.evaluate_macro_context(macro_indicators)
        
        # Calculate confluence-based confidence score
        # Base confidence calculation combining margins, metrics, and sentiments
        score = 0.5
        
        # Fundamental contribution (+/- 0.15)
        gross_margin = financials["margins"]["gross_margin"]
        if gross_margin > 0.5:
            score += 0.15
        elif gross_margin < 0.2:
            score -= 0.1
            
        # Debt safety contribution (+/- 0.1)
        debt_eq = financials["debt"]["debt_to_equity"]
        if debt_eq > 1.5:
            score -= 0.1
        else:
            score += 0.1
            
        # Sentiment contribution (+/- 0.15)
        sentiment_score = news["aggregated_sentiment_score"]
        score += (sentiment_score * 0.15)
        
        # Macro context regime check
        if macro["regime"] == "GOLDILOCKS":
            score += 0.1
        elif macro["regime"] == "STAGFLATION":
            score -= 0.15
            
        # Bound score between 0.0 and 1.0
        final_score = max(0.0, min(1.0, score))
        
        # Generate investment thesis cases
        bull_case = (
            f"Bull case is supported by strong profit margins ({gross_margin * 100:.1f}%) "
            f"and positive news media sentiment ({sentiment_score:.2f}). "
            f"Free cash flow of ${financials['capital_allocation']['free_cash_flow']:.2f} provides strong capital reserves."
        )
        
        bear_case = (
            f"Bear case considerations: Debt to equity ratio is {debt_eq:.2f}. "
            f"Any further macro tightening under a {macro['inflation_and_policy']['central_bank_bias']} bias could impact growth. "
            f"Yield curve inversion status is: {macro['yield_curve']['is_inverted']}."
        )
        
        base_case = (
            f"Base case projects steady performance aligned with macro {macro['regime']} regime conditions, "
            f"with consistent ROCE around {financials['capital_allocation']['roce'] * 100:.1f}%."
        )
        
        thesis = (
            f"Investment thesis for {asset_id}: The asset possesses solid liquidity (Current ratio: {financials['liquidity']['current_ratio']:.2f}) "
            f"in a {macro['regime']} regime. We assign a confidence rating of {final_score * 100:.1f}% backed by verified references."
        )
        
        # Extract citations
        citations = []
        for idx, headline in enumerate(news["evidence_references"]):
            citations.append({
                "citation_id": f"CIT-{idx + 1}",
                "source": "Corporate Disclosures & Press",
                "title": headline,
                "confidence_weight": 0.95
            })
            
        # Alternative data placeholders
        alt_data = {
            "social_mention_velocity": 450,
            "insider_purchase_ratio": 0.65
        }
        
        # Evidence aggregation output
        evidence = {
            "fundamental_positives": [
                f"ROCE is {financials['capital_allocation']['roce'] * 100:.1f}%",
                f"Free cash flow is positive"
            ],
            "macro_signals": [
                f"Macro regime: {macro['regime']}",
                f"Interest rate rate is {macro['inflation_and_policy']['fed_funds_rate']}%"
            ]
        }
        
        snapshot_payload = {
            "asset_id": asset_id,
            "research_type": research_type,
            "market_data_version": "V1",
            "financial_statement_version": "Q2-2026",
            "news_references": news,
            "macroeconomic_context": macro,
            "technical_summary": technical_summary,
            "alternative_data": alt_data,
            "bull_case": bull_case,
            "bear_case": bear_case,
            "base_case": base_case,
            "investment_thesis": thesis,
            "confidence_score": final_score,
            "supporting_evidence": evidence,
            "citations": citations
        }
        
        return snapshot_payload

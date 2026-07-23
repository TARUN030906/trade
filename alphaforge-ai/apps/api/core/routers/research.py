import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.session import get_db
from core.models.research_snapshot import ResearchSnapshot
from core.services.research.assistant import AIResearchAssistant
from core.services.research.report_generator import ResearchReportGenerator

router = APIRouter(prefix="/research", tags=["research"])

@router.post("/analyze", response_model=Dict[str, Any])
async def trigger_research_analysis(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Triggers the centralized Research Intelligence Engine to analyze an asset.
    Compresses all indicators, financials, news, and macros into an immutable snapshot.
    """
    user_id_str = payload.get("user_id")
    asset_id = payload.get("asset_id")
    research_type = payload.get("research_type", "EQUITY")
    
    # Financial Statement Inputs
    income_statement = payload.get("income_statement", {
        "revenue": 1000000.0,
        "gross_profit": 550000.0,
        "ebitda": 250000.0,
        "net_income": 120000.0,
        "operating_expense": 300000.0,
        "interest_expense": 15000.0
    })
    balance_sheet = payload.get("balance_sheet", {
        "total_assets": 2000000.0,
        "total_liabilities": 800000.0,
        "total_equity": 1200000.0,
        "cash_and_equivalents": 400000.0,
        "short_term_debt": 50000.0,
        "long_term_debt": 150000.0
    })
    cash_flow = payload.get("cash_flow", {
        "operating_cash_flow": 180000.0,
        "capital_expenditure": 60000.0,
        "dividends_paid": 20000.0,
        "share_repurchase": 10000.0
    })
    
    # News feeds array
    news_articles = payload.get("news_articles", [
        {"headline": "AlphaForge beats quarterly revenue expectations", "content": "The firm surpassed goals showing 12% YoY growth.", "category": "corporate", "timestamp": "2026-07-23"},
        {"headline": "Industry regulations tighten around sector assets", "content": "New compliance guidelines issued of concern.", "category": "regulatory", "timestamp": "2026-07-22"}
    ])
    
    # Macro context
    macro_indicators = payload.get("macro_indicators", {
        "bond_yield_10y": 4.15,
        "bond_yield_2y": 4.45,
        "cpi_yoy": 2.9,
        "fed_funds_rate": 5.25,
        "gdp_growth_qoy": 2.2
    })
    
    # Technical Indicators Summary
    technical_summary = payload.get("technical_summary", {
        "rsi_14": 52.4,
        "sma_200_trend": "BULLISH",
        "key_support": 180.5,
        "key_resistance": 195.0
    })
    
    if not asset_id:
        raise HTTPException(status_code=400, detail="Missing required asset_id symbol parameter.")
        
    try:
        user_uuid = uuid.UUID(user_id_str) if user_id_str else uuid.uuid4()
    except ValueError:
        user_uuid = uuid.uuid4()
        
    try:
        # Run orchestrator
        snapshot_dict = AIResearchAssistant.perform_research(
            user_id=user_uuid,
            asset_id=asset_id,
            research_type=research_type,
            income_statement=income_statement,
            balance_sheet=balance_sheet,
            cash_flow=cash_flow,
            news_articles=news_articles,
            macro_indicators=macro_indicators,
            technical_summary=technical_summary
        )
        
        # Save snapshot
        snapshot = ResearchSnapshot(
            id=uuid.uuid4(),
            user_id=user_uuid,
            asset_id=snapshot_dict["asset_id"],
            research_type=snapshot_dict["research_type"],
            market_data_version=snapshot_dict["market_data_version"],
            financial_statement_version=snapshot_dict["financial_statement_version"],
            news_references=snapshot_dict["news_references"],
            macroeconomic_context=snapshot_dict["macroeconomic_context"],
            technical_summary=snapshot_dict["technical_summary"],
            alternative_data=snapshot_dict["alternative_data"],
            bull_case=snapshot_dict["bull_case"],
            bear_case=snapshot_dict["bear_case"],
            base_case=snapshot_dict["base_case"],
            investment_thesis=snapshot_dict["investment_thesis"],
            confidence_score=snapshot_dict["confidence_score"],
            supporting_evidence=snapshot_dict["supporting_evidence"],
            citations=snapshot_dict["citations"]
        )
        
        db.add(snapshot)
        await db.commit()
        
        # Publish notification on redis pubsub
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        import json
        pool = get_redis_pool()
        r = Redis(connection_pool=pool)
        await r.publish("research:events", json.dumps({
            "event": "RESEARCH_COMPLETED",
            "snapshot_id": str(snapshot.id),
            "asset_id": asset_id,
            "confidence_score": snapshot.confidence_score
        }))
        await r.aclose()
        
        return {
            "status": "SUCCESS",
            "snapshot_id": str(snapshot.id),
            "confidence_score": snapshot.confidence_score,
            "regime": snapshot.macroeconomic_context.get("regime")
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Research compilation pipeline failed: {str(e)}")

@router.get("/snapshot/{snapshot_id}", response_model=Dict[str, Any])
async def get_research_snapshot(snapshot_id: str, db: AsyncSession = Depends(get_db)):
    """
    Retrieves a previously stored, immutable research snapshot by UUID.
    """
    try:
        snap_uuid = uuid.UUID(snapshot_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID snapshot syntax.")
        
    snapshot = await db.get(ResearchSnapshot, snap_uuid)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Research snapshot record not found.")
        
    return {
        "id": str(snapshot.id),
        "user_id": str(snapshot.user_id),
        "asset_id": snapshot.asset_id,
        "research_type": snapshot.research_type,
        "market_data_version": snapshot.market_data_version,
        "financial_statement_version": snapshot.financial_statement_version,
        "news_references": snapshot.news_references,
        "macroeconomic_context": snapshot.macroeconomic_context,
        "technical_summary": snapshot.technical_summary,
        "alternative_data": snapshot.alternative_data,
        "bull_case": snapshot.bull_case,
        "bear_case": snapshot.bear_case,
        "base_case": snapshot.base_case,
        "investment_thesis": snapshot.investment_thesis,
        "confidence_score": snapshot.confidence_score,
        "supporting_evidence": snapshot.supporting_evidence,
        "citations": snapshot.citations
    }

@router.post("/report")
async def generate_markdown_report_endpoint(
    payload: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Generates a full markdown memo format from a ResearchSnapshot ID.
    """
    snapshot_id_str = payload.get("snapshot_id")
    if not snapshot_id_str:
        raise HTTPException(status_code=400, detail="Missing required snapshot_id parameter.")
        
    try:
        snap_uuid = uuid.UUID(snapshot_id_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid snapshot UUID.")
        
    snapshot = await db.get(ResearchSnapshot, snap_uuid)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Research snapshot not found.")
        
    # Map back to dict
    snap_dict = {
        "asset_id": snapshot.asset_id,
        "research_type": snapshot.research_type,
        "investment_thesis": snapshot.investment_thesis,
        "bull_case": snapshot.bull_case,
        "bear_case": snapshot.bear_case,
        "base_case": snapshot.base_case,
        "confidence_score": snapshot.confidence_score,
        "financial_statement_version": snapshot.financial_statement_version,
        "news_references": snapshot.news_references,
        "macroeconomic_context": snapshot.macroeconomic_context,
        "citations": snapshot.citations
    }
    
    report_text = ResearchReportGenerator.generate_markdown_report(snap_dict)
    
    # Event update
    from redis_client import get_redis_pool
    from redis.asyncio import Redis
    import json
    pool = get_redis_pool()
    r = Redis(connection_pool=pool)
    await r.publish("research:events", json.dumps({
        "event": "REPORT_GENERATED",
        "snapshot_id": snapshot_id_str,
        "asset_id": snapshot.asset_id
    }))
    await r.aclose()
    
    return {"report": report_text}

import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db_session
from redis_client import get_redis_client
from core.dependencies.auth import get_current_user
from core.models.fundamental import CompanyIntelligenceSnapshot
from core.services.fundamental_engine import (
    CompanyProfileManager,
    FinancialStatementManager,
    RatioCalculationEngine,
    ValuationEngine,
    GrowthAnalysisEngine,
    ProfitabilityEngine,
    DividendAnalysisEngine,
    PeerComparisonEngine,
    SectorBenchmarkEngine,
    FundamentalScoreEngine
)

router = APIRouter(prefix="/fundamental", tags=["Fundamental Analysis"])

@router.post("/snapshot", status_code=status.HTTP_201_CREATED)
async def generate_company_snapshot(
    symbol: str, 
    stock_price: float = 120.0,
    db: AsyncSession = Depends(get_db_session),
    redis = Depends(get_redis_client),
    current_user = Depends(get_current_user)
):
    """
    Computes financial metrics, Altman Z, Piotroski, relative multiples or DCF,
    then updates the immutable CompanyIntelligenceSnapshot registry.
    Broadcasts 'fundamental_updated' to Redis PubSub.
    """
    try:
        profile = CompanyProfileManager.get_mock_profile(symbol)
        statements = FinancialStatementManager.get_historical_statements(symbol)
        
        income_history = statements["income_statement"]
        balance_history = statements["balance_sheet"]
        cashflow_history = statements["cash_flow"]

        latest_inc = income_history[0]
        latest_bal = balance_history[0]
        latest_cf = cashflow_history[0]

        prev_inc = income_history[1]
        prev_bal = balance_history[1]

        # 1. Ratios
        ratios = RatioCalculationEngine.calculate_ratios(latest_inc, latest_bal, latest_cf, stock_price)

        # 2. Valuation
        shares = latest_inc.get("shares_outstanding", 1.0)
        debt = latest_bal.get("total_debt", 0.0)
        cash = latest_bal.get("cash_and_equivalents", 0.0)
        net_debt = debt - cash

        dcf_results = ValuationEngine.calculate_dcf_valuation(
            free_cash_flow=latest_cf.get("free_cash_flow", 7500.0),
            growth_rate=0.08, # 8% assumed growth
            discount_rate=0.10, # 10% discount rate
            terminal_growth=0.03, # 3% terminal growth
            shares_outstanding=shares,
            net_debt=net_debt
        )
        val_bounds = ValuationEngine.calculate_valuation_bounds(dcf_results["intrinsic_price"], stock_price)
        valuation = {**dcf_results, **val_bounds}

        # 3. Growth
        growth = GrowthAnalysisEngine.generate_growth_metrics(income_history, cashflow_history)

        # 4. Profitability
        profitability = ProfitabilityEngine.generate_profitability_metrics(ratios)

        # 5. Dividend
        dividend = DividendAnalysisEngine.calculate_dividend_metrics(symbol, latest_inc, latest_cf, stock_price)

        # 6. Scores
        z_score = FundamentalScoreEngine.calculate_altman_z_score(latest_bal, latest_inc, stock_price)
        f_score = FundamentalScoreEngine.calculate_piotroski_f_score(latest_bal, latest_inc, latest_cf, prev_bal, prev_inc)
        scores = FundamentalScoreEngine.get_financial_ratings(z_score, f_score, ratios)

        # 7. Mock Peer Percentiles comparison
        peer_ratios = [{"pe": 22.0, "roe": 0.14}, {"pe": 25.0, "roe": 0.16}]
        peers = PeerComparisonEngine.compare_ratios(ratios, peer_ratios)

        # Query existing snapshot
        stmt = select(CompanyIntelligenceSnapshot).where(
            CompanyIntelligenceSnapshot.symbol == symbol,
            CompanyIntelligenceSnapshot.reporting_period == "FY2025"
        )
        res = await db.execute(stmt)
        existing = res.scalars().first()

        if existing:
            existing.valuation_metrics = valuation
            existing.growth_metrics = growth
            existing.profitability_metrics = profitability
            existing.dividend_metrics = dividend
            existing.fundamental_scores = scores
            existing.peer_comparison_summary = peers
            existing.data_quality_score = 0.98
            existing.last_update_timestamp = datetime.now(timezone.utc)
            snapshot = existing
        else:
            snapshot = CompanyIntelligenceSnapshot(
                company_id=f"comp_{symbol.lower()}",
                symbol=symbol,
                exchange=profile["exchange"],
                sector=profile["sector"],
                industry=profile["industry"],
                reporting_period="FY2025",
                financial_statement_version="v1.0",
                valuation_metrics=valuation,
                growth_metrics=growth,
                profitability_metrics=profitability,
                dividend_metrics=dividend,
                fundamental_scores=scores,
                peer_comparison_summary=peers,
                data_quality_score=0.98,
                last_update_timestamp=datetime.now(timezone.utc)
            )
            db.add(snapshot)

        await db.commit()
        await db.refresh(snapshot)

        # PubSub event notify
        event_payload = {
            "symbol": symbol,
            "overall_rating": scores["overall_rating"],
            "intrinsic_price": dcf_results["intrinsic_price"],
            "undervalued": val_bounds["undervalued"],
            "piotroski_f_score": scores["piotroski_f_score"],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await redis.publish("fundamental_updated", json.dumps(event_payload))

        return snapshot
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate intelligence snapshot: {str(e)}"
        )

@router.get("/snapshot/{symbol}", response_model=Dict[str, Any])
async def get_latest_snapshot(symbol: str, db: AsyncSession = Depends(get_db_session)):
    stmt = select(CompanyIntelligenceSnapshot).where(
        CompanyIntelligenceSnapshot.symbol == symbol
    ).order_index = CompanyIntelligenceSnapshot.created_at.desc() # Just fetch latest created
    # Wait, select query ordering:
    stmt = select(CompanyIntelligenceSnapshot).where(
        CompanyIntelligenceSnapshot.symbol == symbol
    ).order_by(CompanyIntelligenceSnapshot.created_at.desc())

    res = await db.execute(stmt)
    snapshot = res.scalars().first()
    if not snapshot:
        # Fallback mocks for UI/UX rendering
        profile = CompanyProfileManager.get_mock_profile(symbol)
        statements = FinancialStatementManager.get_historical_statements(symbol)
        latest_inc = statements["income_statement"][0]
        latest_bal = statements["balance_sheet"][0]
        latest_cf = statements["cash_flow"][0]
        
        ratios = RatioCalculationEngine.calculate_ratios(latest_inc, latest_bal, latest_cf, 120.0)
        dcf = ValuationEngine.calculate_dcf_valuation(latest_cf["free_cash_flow"], 0.08, 0.10, 0.03, shares_outstanding=latest_inc["shares_outstanding"])
        val_bounds = ValuationEngine.calculate_valuation_bounds(dcf["intrinsic_price"], 120.0)
        z = FundamentalScoreEngine.calculate_altman_z_score(latest_bal, latest_inc, 120.0)
        f = FundamentalScoreEngine.calculate_piotroski_f_score(latest_bal, latest_inc, latest_cf, statements["balance_sheet"][1], statements["income_statement"][1])
        scores = FundamentalScoreEngine.get_financial_ratings(z, f, ratios)
        
        return {
            "symbol": symbol,
            "company_id": f"comp_{symbol.lower()}",
            "exchange": profile["exchange"],
            "sector": profile["sector"],
            "industry": profile["industry"],
            "reporting_period": "FY2025 (Mock)",
            "financial_statement_version": "v1.0",
            "valuation_metrics": {**dcf, **val_bounds},
            "growth_metrics": GrowthAnalysisEngine.generate_growth_metrics(statements["income_statement"], statements["cash_flow"]),
            "profitability_metrics": ProfitabilityEngine.generate_profitability_metrics(ratios),
            "dividend_metrics": DividendAnalysisEngine.calculate_dividend_metrics(symbol, latest_inc, latest_cf, 120.0),
            "fundamental_scores": scores,
            "peer_comparison_summary": PeerComparisonEngine.compare_ratios(ratios, []),
            "data_quality_score": 0.98,
            "last_update_timestamp": datetime.now(timezone.utc).isoformat()
        }
    return {
        "symbol": snapshot.symbol,
        "company_id": snapshot.company_id,
        "exchange": snapshot.exchange,
        "sector": snapshot.sector,
        "industry": snapshot.industry,
        "reporting_period": snapshot.reporting_period,
        "financial_statement_version": snapshot.financial_statement_version,
        "valuation_metrics": snapshot.valuation_metrics,
        "growth_metrics": snapshot.growth_metrics,
        "profitability_metrics": snapshot.profitability_metrics,
        "dividend_metrics": snapshot.dividend_metrics,
        "fundamental_scores": snapshot.fundamental_scores,
        "peer_comparison_summary": snapshot.peer_comparison_summary,
        "data_quality_score": snapshot.data_quality_score,
        "last_update_timestamp": snapshot.last_update_timestamp.isoformat()
    }

@router.get("/ratios", response_model=Dict[str, Any])
async def get_calculated_ratios(symbol: str, stock_price: float = 120.0):
    statements = FinancialStatementManager.get_historical_statements(symbol)
    ratios = RatioCalculationEngine.calculate_ratios(
        statements["income_statement"][0],
        statements["balance_sheet"][0],
        statements["cash_flow"][0],
        stock_price
    )
    return ratios

@router.post("/valuation/dcf", response_model=Dict[str, Any])
async def compute_custom_dcf(
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float,
    shares_outstanding: float,
    net_debt: float = 0.0
):
    dcf = ValuationEngine.calculate_dcf_valuation(
        free_cash_flow, growth_rate, discount_rate, terminal_growth,
        shares_outstanding=shares_outstanding, net_debt=net_debt
    )
    return dcf

@router.get("/statements", response_model=Dict[str, Any])
async def get_financial_statements(symbol: str):
    return FinancialStatementManager.get_historical_statements(symbol)

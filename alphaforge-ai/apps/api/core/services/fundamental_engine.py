import numpy as np
from typing import Dict, Any, List

class CompanyProfileManager:
    @staticmethod
    def get_mock_profile(symbol: str) -> Dict[str, Any]:
        return {
            "symbol": symbol,
            "company_name": f"{symbol.split('_')[0].upper()} Enterprises Ltd",
            "exchange": "NSE",
            "sector": "Technology",
            "industry": "IT Infrastructure Services",
            "market_cap": 125000000000.0, # 125B INR
            "isin": "INE123A01024",
            "description": "AlphaForge custom company overview and intelligence tracker.",
            "management": [
                {"name": "S. Rajesh Kumar", "designation": "CEO & MD"},
                {"name": "Meera Swaminathan", "designation": "CFO"}
            ],
            "shareholding_pattern": {
                "promoters": 54.2,
                "fii": 18.5,
                "dii": 12.3,
                "public": 15.0
            }
        }

class FinancialStatementManager:
    @staticmethod
    def get_historical_statements(symbol: str) -> Dict[str, List[Dict[str, Any]]]:
        # Returns 3 years of standardized statement entities
        return {
            "income_statement": [
                {
                    "period": "FY2025", 
                    "revenue": 50000.0, 
                    "ebitda": 15000.0, 
                    "ebit": 12000.0,
                    "interest_expense": 1500.0, 
                    "tax_expense": 2500.0, 
                    "net_income": 8000.0,
                    "eps": 8.0, 
                    "shares_outstanding": 1000.0
                },
                {
                    "period": "FY2024", 
                    "revenue": 42000.0, 
                    "ebitda": 12000.0, 
                    "ebit": 9500.0,
                    "interest_expense": 1600.0, 
                    "tax_expense": 1900.0, 
                    "net_income": 6000.0,
                    "eps": 6.0, 
                    "shares_outstanding": 1000.0
                },
                {
                    "period": "FY2023", 
                    "revenue": 35000.0, 
                    "ebitda": 9800.0, 
                    "ebit": 8000.0,
                    "interest_expense": 1800.0, 
                    "tax_expense": 1500.0, 
                    "net_income": 4700.0,
                    "eps": 4.7, 
                    "shares_outstanding": 1000.0
                }
            ],
            "balance_sheet": [
                {
                    "period": "FY2025",
                    "total_assets": 85000.0,
                    "cash_and_equivalents": 12000.0,
                    "current_assets": 32000.0,
                    "inventory": 8000.0,
                    "receivables": 10000.0,
                    "total_liabilities": 45000.0,
                    "current_liabilities": 18000.0,
                    "total_debt": 25000.0,
                    "shareholders_equity": 40000.0,
                    "retained_earnings": 15000.0
                },
                {
                    "period": "FY2024",
                    "total_assets": 75000.0,
                    "cash_and_equivalents": 9005.0,
                    "current_assets": 28000.0,
                    "inventory": 7000.0,
                    "receivables": 9000.0,
                    "total_liabilities": 41000.0,
                    "current_liabilities": 17000.0,
                    "total_debt": 24000.0,
                    "shareholders_equity": 34000.0,
                    "retained_earnings": 11000.0
                },
                {
                    "period": "FY2023",
                    "total_assets": 65000.0,
                    "cash_and_equivalents": 7500.0,
                    "current_assets": 22000.0,
                    "inventory": 6000.0,
                    "receivables": 7500.0,
                    "total_liabilities": 37000.0,
                    "current_liabilities": 16000.0,
                    "total_debt": 22050.0,
                    "shareholders_equity": 28000.0,
                    "retained_earnings": 8000.0
                }
            ],
            "cash_flow": [
                {
                    "period": "FY2025",
                    "operating_cash_flow": 11000.0,
                    "capital_expenditures": -3500.0,
                    "dividend_paid": -2000.0,
                    "free_cash_flow": 7500.0
                },
                {
                    "period": "FY2024",
                    "operating_cash_flow": 8900.0,
                    "capital_expenditures": -3000.0,
                    "dividend_paid": -1800.0,
                    "free_cash_flow": 5900.0
                },
                {
                    "period": "FY2023",
                    "operating_cash_flow": 7000.0,
                    "capital_expenditures": -2500.0,
                    "dividend_paid": -1500.0,
                    "free_cash_flow": 4500.0
                }
            ]
        }


class RatioCalculationEngine:
    @staticmethod
    def calculate_ratios(inc: Dict[str, Any], bal: Dict[str, Any], cf: Dict[str, Any], stock_price: float) -> Dict[str, Any]:
        """
        Calculates all required valuation, liquidity, coverage, and profitability ratios.
        """
        # Income statement inputs
        rev = inc.get("revenue", 0.0)
        ebitda = inc.get("ebitda", 0.0)
        ebit = inc.get("ebit", 0.0)
        net_income = inc.get("net_income", 0.0)
        eps = inc.get("eps", 0.0)
        shares = inc.get("shares_outstanding", 1.0)
        interest = inc.get("interest_expense", 1.0)

        # Balance sheet inputs
        assets = bal.get("total_assets", 1.0)
        cur_assets = bal.get("current_assets", 0.0)
        cur_liab = bal.get("current_liabilities", 1.0)
        inventory = bal.get("inventory", 0.0)
        debt = bal.get("total_debt", 0.0)
        equity = bal.get("shareholders_equity", 1.0)
        cash = bal.get("cash_and_equivalents", 0.0)

        # Cash flow inputs
        fcf = cf.get("free_cash_flow", 0.0)

        # Calculations
        book_value = equity / shares if shares > 0 else 0.0
        pe = stock_price / eps if eps > 0 else 0.0
        pb = stock_price / book_value if book_value > 0 else 0.0
        ps = stock_price / (rev / shares) if (shares > 0 and rev > 0) else 0.0
        
        # EV metrics
        market_cap = stock_price * shares
        enterprise_value = market_cap + debt - cash
        ev_ebitda = enterprise_value / ebitda if ebitda > 0 else 0.0

        roe = net_income / equity if equity > 0 else 0.0
        roa = net_income / assets if assets > 0 else 0.0
        roce = ebit / (assets - cur_liab) if (assets - cur_liab) > 0 else 0.0

        debt_to_equity = debt / equity if equity > 0 else 0.0
        current_ratio = cur_assets / cur_liab if cur_liab > 0 else 0.0
        quick_ratio = (cur_assets - inventory) / cur_liab if cur_liab > 0 else 0.0
        interest_coverage = ebit / interest if interest > 0 else 0.0

        operating_margin = ebit / rev if rev > 0 else 0.0
        net_margin = net_income / rev if rev > 0 else 0.0
        gross_margin = ebitda / rev if rev > 0 else 0.0  # Proxy for gross profit indicator
        fcf_yield = fcf / market_cap if market_cap > 0 else 0.0

        return {
            "eps": float(eps),
            "book_value": float(book_value),
            "pe": float(pe),
            "forward_pe": float(pe * 0.95),  # Simplified forward proxy
            "peg": float(pe / 12.0) if pe > 0 else 0.0, # Assumes 12% growth
            "price_to_book": float(pb),
            "price_to_sales": float(ps),
            "ev_ebitda": float(ev_ebitda),
            "roe": float(roe),
            "roa": float(roa),
            "roce": float(roce),
            "debt_to_equity": float(debt_to_equity),
            "current_ratio": float(current_ratio),
            "quick_ratio": float(quick_ratio),
            "interest_coverage": float(interest_coverage),
            "operating_margin": float(operating_margin),
            "net_margin": float(net_margin),
            "gross_margin": float(gross_margin),
            "fcf_yield": float(fcf_yield)
        }


class ValuationEngine:
    @staticmethod
    def calculate_dcf_valuation(
        free_cash_flow: float,
        growth_rate: float,
        discount_rate: float,
        terminal_growth: float,
        projection_years: int = 5,
        shares_outstanding: float = 1.0,
        net_debt: float = 0.0
    ) -> Dict[str, Any]:
        """
        Intrinsic valuation modeling using Discounted Cash Flow (DCF).
        """
        fcf_projections = []
        discount_factors = []
        present_values = []

        current_fcf = free_cash_flow
        for year in range(1, projection_years + 1):
            projected = current_fcf * (1 + growth_rate)
            factor = 1 / ((1 + discount_rate) ** year)
            pv = projected * factor

            fcf_projections.append(projected)
            discount_factors.append(factor)
            present_values.append(pv)
            current_fcf = projected

        # Terminal Value calculation (using Gordon Growth Model)
        terminal_fcf = fcf_projections[-1] * (1 + terminal_growth)
        terminal_value = terminal_fcf / (discount_rate - terminal_growth)
        terminal_value_pv = terminal_value * discount_factors[-1]

        enterprise_value = sum(present_values) + terminal_value_pv
        equity_value = enterprise_value - net_debt
        intrinsic_price = equity_value / shares_outstanding if shares_outstanding > 0 else 0.0

        return {
            "projections": [float(v) for v in fcf_projections],
            "terminal_value": float(terminal_value),
            "terminal_value_pv": float(terminal_value_pv),
            "enterprise_value": float(enterprise_value),
            "equity_value": float(equity_value),
            "intrinsic_price": float(intrinsic_price)
        }

    @staticmethod
    def calculate_valuation_bounds(intrinsic_price: float, current_price: float) -> Dict[str, Any]:
        margin_of_safety = (intrinsic_price - current_price) / intrinsic_price if intrinsic_price > 0 else 0.0
        return {
            "intrinsic_price": intrinsic_price,
            "current_price": current_price,
            "margin_of_safety": float(margin_of_safety),
            "undervalued": margin_of_safety >= 0.20 # 20% Margin of Safety threshold
        }


class GrowthAnalysisEngine:
    @staticmethod
    def calculate_cagr(history: List[float]) -> float:
        """
        Calculates CAGR = (ending_value / beginning_value) ** (1 / n) - 1
        """
        if len(history) < 2 or history[-1] <= 0 or history[0] <= 0:
            return 0.0
        n = len(history) - 1
        return float((history[0] / history[-1]) ** (1 / n) - 1) # Assumes index 0 is latest (FY25), indexing backwards

    @staticmethod
    def generate_growth_metrics(incomes: List[Dict[str, Any]], cashflows: List[Dict[str, Any]]) -> Dict[str, Any]:
        revs = [inc.get("revenue", 1.0) for inc in incomes]
        eps_list = [inc.get("eps", 1.0) for inc in incomes]
        profits = [inc.get("net_income", 1.0) for inc in incomes]
        fcfs = [cf.get("free_cash_flow", 1.0) for cf in cashflows]

        # YoY growth
        revenue_growth_yoy = (revs[0] - revs[1]) / revs[1] if len(revs) > 1 and revs[1] > 0 else 0.0
        eps_growth_yoy = (eps_list[0] - eps_list[1]) / eps_list[1] if len(eps_list) > 1 and eps_list[1] > 0 else 0.0

        return {
            "revenue_growth_yoy": float(revenue_growth_yoy),
            "eps_growth_yoy": float(eps_growth_yoy),
            "revenue_cagr_3yr": GrowthAnalysisEngine.calculate_cagr(revs),
            "eps_cagr_3yr": GrowthAnalysisEngine.calculate_cagr(eps_list),
            "profit_cagr_3yr": GrowthAnalysisEngine.calculate_cagr(profits),
            "cash_flow_growth_yoy": float((fcfs[0] - fcfs[1]) / fcfs[1]) if (len(fcfs) > 1 and fcfs[1] > 0) else 0.0
        }


class ProfitabilityEngine:
    @staticmethod
    def generate_profitability_metrics(ratios: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "roe": ratios.get("roe", 0.0),
            "roa": ratios.get("roa", 0.0),
            "roce": ratios.get("roce", 0.0),
            "operating_margin": ratios.get("operating_margin", 0.0),
            "net_margin": ratios.get("net_margin", 0.0),
            "gross_margin": ratios.get("gross_margin", 0.0)
        }


class DividendAnalysisEngine:
    @staticmethod
    def calculate_dividend_metrics(symbol: str, income: Dict[str, Any], cashflow: Dict[str, Any], stock_price: float) -> Dict[str, Any]:
        # Yield = Absolute Dividend / Price
        # Dividend paid from cashflow
        div_paid = abs(cashflow.get("dividend_paid", 0.0))
        shares = income.get("shares_outstanding", 1.0)
        dps = div_paid / shares if shares > 0 else 0.0
        
        div_yield = dps / stock_price if stock_price > 0 else 0.0
        payout = div_paid / income.get("net_income", 1.0) if income.get("net_income", 0.0) > 0 else 0.0

        return {
            "dividend_yield": float(div_yield),
            "payout_ratio": float(payout),
            "dps": float(dps),
            "dividend_growth_3yr": 0.082 # Mock historical trend
        }


class PeerComparisonEngine:
    @staticmethod
    def compare_ratios(own_ratios: Dict[str, Any], sector_peers: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Returns simple percentiles
        pe_list = [p.get("pe", 15.0) for p in sector_peers] + [own_ratios.get("pe", 20.0)]
        sorted_pe = sorted(pe_list)
        position = sorted_pe.index(own_ratios.get("pe", 20.0))
        pe_percentile = position / len(pe_list) if len(pe_list) > 0 else 0.5

        return {
            "pe_percentile": float(pe_percentile),
            "sector_average_pe": float(np.mean(pe_list)),
            "outperforming_peers_count": sum(1 for p in sector_peers if p.get("roe", 0.10) < own_ratios.get("roe", 0.15))
        }


class SectorBenchmarkEngine:
    @staticmethod
    def get_benchmarks(sector: str) -> Dict[str, Any]:
        return {
            "sector_name": sector or "Technology",
            "average_pe": 24.5,
            "average_roe": 0.165,
            "average_operating_margin": 0.18,
            "average_current_ratio": 1.75
        }


class FundamentalScoreEngine:
    @staticmethod
    def calculate_altman_z_score(bal: Dict[str, Any], inc: Dict[str, Any], stock_price: float) -> float:
        """
        Z-Score = 1.2*X1 + 1.4*X2 + 3.3*X3 + 0.6*X4 + 0.99*X5
        X1 = Working Capital / Total Assets
        X2 = Retained Earnings / Total Assets
        X3 = EBIT / Total Assets
        X4 = Market Cap / Total Liabilities
        X5 = Sales / Total Assets
        """
        assets = bal.get("total_assets", 1.0)
        cur_assets = bal.get("current_assets", 0.0)
        cur_liab = bal.get("current_liabilities", 0.0)
        working_capital = cur_assets - cur_liab

        retained = bal.get("retained_earnings", 0.0)
        ebit = inc.get("ebit", 0.0)
        
        shares = inc.get("shares_outstanding", 1.0)
        market_cap = stock_price * shares
        liabilities = bal.get("total_liabilities", 1.0)
        
        sales = inc.get("revenue", 0.0)

        x1 = working_capital / assets
        x2 = retained / assets
        x3 = ebit / assets
        x4 = market_cap / liabilities
        x5 = sales / assets

        z = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 0.999 * x5
        return float(z)

    @staticmethod
    def calculate_piotroski_f_score(bal: Dict[str, Any], inc: Dict[str, Any], cf: Dict[str, Any], prev_bal: Dict[str, Any], prev_inc: Dict[str, Any]) -> int:
        """
        Piotroski F-score evaluates 9 metrics tracking Profitability, Leverage, and Efficiency.
        """
        score = 0
        
        # 1. Profitability (Return on Assets > 0)
        roa = inc.get("net_income", 0.0) / bal.get("total_assets", 1.0)
        if roa > 0: score += 1
        
        # 2. Operating Cash Flow > 0
        ocf = cf.get("operating_cash_flow", 0.0)
        if ocf > 0: score += 1

        # 3. Increase in RoA YoY
        prev_roa = prev_inc.get("net_income", 0.0) / prev_bal.get("total_assets", 1.0)
        if roa > prev_roa: score += 1

        # 4. Cash Flow from Operations > Net income
        if ocf > inc.get("net_income", 0.0): score += 1

        # 5. Long term debt ratio YoY (decrease > score)
        debt_to_assets = bal.get("total_debt", 0.0) / bal.get("total_assets", 1.0)
        prev_debt_to_assets = prev_bal.get("total_debt", 0.0) / prev_bal.get("total_assets", 1.0)
        if debt_to_assets < prev_debt_to_assets: score += 1

        # 6. Current Ratio YoY (increase > score)
        curr_ratio = bal.get("current_assets", 0.0) / bal.get("current_liabilities", 1.0)
        prev_curr_ratio = prev_bal.get("current_assets", 0.0) / prev_bal.get("current_liabilities", 1.0)
        if curr_ratio > prev_curr_ratio: score += 1

        # 7. No dilution (shares outstanding YoY equal or less)
        if inc.get("shares_outstanding", 1.0) <= prev_inc.get("shares_outstanding", 1.0):
            score += 1

        # 8. Gross margin YoY (increase > score)
        margin = inc.get("ebitda", 0.0) / inc.get("revenue", 1.0)
        prev_margin = prev_inc.get("ebitda", 0.0) / prev_inc.get("revenue", 1.0)
        if margin > prev_margin: score += 1

        # 9. Asset turnover ratio YoY (increase > score)
        turnover = inc.get("revenue", 0.0) / bal.get("total_assets", 1.0)
        prev_turnover = prev_inc.get("revenue", 0.0) / prev_bal.get("total_assets", 1.0)
        if turnover > prev_turnover: score += 1

        return int(score)

    @staticmethod
    def get_financial_ratings(altman_z: float, piotroski_f: int, ratios: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determines component-level scoring indices (0-100 scale) and overall fundamental rating (1-5 stars).
        """
        # Health Score based on Piotroski (60%) and Altman Z (> 3.0 is safe)
        z_score_mapped = min(100.0, max(0.0, (altman_z / 3.0) * 80.0))
        f_score_mapped = (piotroski_f / 9.0) * 100.0
        health_score = int(0.4 * z_score_mapped + 0.6 * f_score_mapped)

        # Valuation Score
        pe = ratios.get("pe", 20.0)
        val_score = int(min(100.0, max(0.0, 100 - (pe * 2.5)))) # Lower P/E -> Higher Value Score

        # Growth Score
        roe = ratios.get("roe", 0.15)
        growth_score = int(min(100.0, max(0.0, roe * 400.0)))

        # Quality Score
        roce = ratios.get("roce", 0.15)
        margin = ratios.get("net_margin", 0.10)
        quality_score = int(min(100.0, max(0.0, (roce * 250.0) + (margin * 300.0))))

        avg_score = (health_score + val_score + growth_score + quality_score) / 4.0
        overall_stars = max(1.0, min(5.0, round((avg_score / 20.0), 1)))

        return {
            "health_score": health_score,
            "valuation_score": val_score,
            "growth_score": growth_score,
            "quality_score": quality_score,
            "altman_z_score": float(altman_z),
            "piotroski_f_score": int(piotroski_f),
            "overall_rating": float(overall_stars)
        }

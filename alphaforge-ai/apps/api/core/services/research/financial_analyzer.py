import numpy as np
from typing import Dict, Any, Optional

class FinancialStatementAnalyzer:
    """
    Sub-engine parsing and calculating professional corporate financial metrics,
    margins, liquidity, debt ratios, and capital allocation structures.
    """
    
    @staticmethod
    def analyze_statements(
        income_statement: Dict[str, float],
        balance_sheet: Dict[str, float],
        cash_flow: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Processes sheet statements data vectors to generate structured ratios.
        """
        # Income inputs
        revenue = income_statement.get("revenue", 1.0)
        gross_profit = income_statement.get("gross_profit", 0.0)
        ebitda = income_statement.get("ebitda", 0.0)
        net_income = income_statement.get("net_income", 0.0)
        operating_expense = income_statement.get("operating_expense", 0.0)
        interest_expense = income_statement.get("interest_expense", 1.0)
        
        # Balance sheet inputs
        assets = balance_sheet.get("total_assets", 1.0)
        liabilities = balance_sheet.get("total_liabilities", 0.0)
        equity = balance_sheet.get("total_equity", 1.0)
        cash_equiv = balance_sheet.get("cash_and_equivalents", 0.0)
        short_debt = balance_sheet.get("short_term_debt", 0.0)
        long_debt = balance_sheet.get("long_term_debt", 0.0)
        
        # Cash flow inputs
        operating_cf = cash_flow.get("operating_cash_flow", 0.0)
        capex = cash_flow.get("capital_expenditure", 0.0)
        dividends_paid = cash_flow.get("dividends_paid", 0.0)
        share_repurchase = cash_flow.get("share_repurchase", 0.0)
        
        # Margins Calculations
        gross_margin = gross_profit / max(1.0, revenue)
        ebitda_margin = ebitda / max(1.0, revenue)
        net_margin = net_income / max(1.0, revenue)
        
        # Debt Metrics
        total_debt = short_debt + long_debt
        debt_to_equity = total_debt / max(1.0, equity)
        interest_coverage = ebitda / max(1.0, interest_expense)
        
        # Liquidity / Cash Position
        cash_ratio = cash_equiv / max(1.0, liabilities)
        current_ratio = assets / max(1.0, liabilities)
        
        # Capital Allocation Efficiency
        free_cash_flow = operating_cf - capex
        roce = ebitda / max(1.0, (assets - liabilities)) # Return on Capital Employed
        payout_ratio = dividends_paid / max(1.0, net_income) if net_income > 0 else 0.0
        
        # Valuation proxies
        # Let's derive proxies for ratios based on average rates
        return {
            "margins": {
                "gross_margin": float(gross_margin),
                "ebitda_margin": float(ebitda_margin),
                "net_margin": float(net_margin)
            },
            "debt": {
                "total_debt": float(total_debt),
                "debt_to_equity": float(debt_to_equity),
                "interest_coverage": float(interest_coverage)
            },
            "liquidity": {
                "current_ratio": float(current_ratio),
                "cash_ratio": float(cash_ratio),
                "cash_and_equivalents": float(cash_equiv)
            },
            "capital_allocation": {
                "free_cash_flow": float(free_cash_flow),
                "roce": float(roce),
                "dividends_paid": float(dividends_paid),
                "share_repurchases": float(share_repurchase),
                "payout_ratio": float(payout_ratio)
            },
            "growth": {
                "revenue_historical_growth": 0.12 # Mocked baseline
            }
        }

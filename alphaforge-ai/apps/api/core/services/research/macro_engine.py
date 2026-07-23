from typing import Dict, Any, List

class MacroAnalysisEngine:
    """
    Sub-engine parsing interest rates CPI/inflation, GDP metrics,
    central bank hawkish/dovish alignments, bond yield spreads, and currencies.
    """
    
    @staticmethod
    def evaluate_macro_context(macro_indicators: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates yield spreads, rates momentum, and overall macro risk environment.
        """
        # Yields
        yield_10y = macro_indicators.get("bond_yield_10y", 4.2)
        yield_2y = macro_indicators.get("bond_yield_2y", 4.5)
        # Yield spread = 10Y - 2Y (Inverted if negative)
        yield_spread = yield_10y - yield_2y
        
        # Inflation & Rates
        inflation_cpi = macro_indicators.get("cpi_yoy", 2.8)
        fed_funds_rate = macro_indicators.get("fed_funds_rate", 5.25)
        real_rate = fed_funds_rate - inflation_cpi
        
        gdp_growth = macro_indicators.get("gdp_growth_qoy", 2.1)
        central_bank_bias = macro_indicators.get("central_bank_bias", "HAWKISH") # HAWKISH, DOVISH, NEUTRAL
        
        # Determine macroeconomic regime classification
        # Regime options: EXPANSION, STAGFLATION, CONTRACTION, GOLDILOCKS
        regime = "EXPANSION"
        if gdp_growth < 0 and inflation_cpi > 3.0:
            regime = "STAGFLATION"
        elif gdp_growth < 0 and inflation_cpi <= 2.0:
            regime = "CONTRACTION"
        elif gdp_growth >= 2.0 and inflation_cpi <= 2.0:
            regime = "GOLDILOCKS"
            
        return {
            "yield_curve": {
                "bond_yield_10y": float(yield_10y),
                "bond_yield_2y": float(yield_2y),
                "spread_10y_2y": float(yield_spread),
                "is_inverted": bool(yield_spread < 0)
            },
            "inflation_and_policy": {
                "cpi_yoy": float(inflation_cpi),
                "fed_funds_rate": float(fed_funds_rate),
                "real_interest_rate_proxy": float(real_rate),
                "central_bank_bias": central_bank_bias
            },
            "regime": regime,
            "currency_basket": macro_indicators.get("currency_basket", {"DXY": 104.2, "EURUSD": 1.08})
        }

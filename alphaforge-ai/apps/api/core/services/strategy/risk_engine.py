import pandas as pd
from typing import Dict, Tuple, Optional
from .models import StrategyDefinition, PositionSizingType, RiskRules, OrderSide

class PositionSizer:
    @staticmethod
    def calculate_size(
        strategy: StrategyDefinition,
        symbol: str,
        current_price: float,
        capital: float,
        atr_value: Optional[float] = None
    ) -> float:
        """
        Calculates execution order sizing based Volatility ATR, Fixed Quantity, Capital, or Risk Percent.
        """
        sizer = strategy.position_sizing
        s_type = sizer.type
        val = sizer.value

        raw_size = 0.0

        if s_type == PositionSizingType.FIXED_QUANTITY:
            raw_size = val
        elif s_type == PositionSizingType.FIXED_CAPITAL:
            raw_size = val / current_price if current_price > 0 else 0.0
        elif s_type == PositionSizingType.RISK_PERCENT:
            # Sizing based on risk percentage of capital.
            # If strategy has stop_loss_pct, we size to lose exactly 'val' percent of capital
            sl_pct = strategy.exit_rules.stop_loss_pct or 0.05
            risk_amount = capital * val
            loss_per_share = current_price * sl_pct
            raw_size = risk_amount / loss_per_share if loss_per_share > 0 else 0.0
        elif s_type == PositionSizingType.VOLATILITY:
            # Volatility Sizing (e.g. 1 ATR risk Unit = 1% capital risk)
            # Size = (Capital * 0.01) / ATR
            if atr_value and atr_value > 0:
                raw_size = (capital * 0.01) / atr_value
            else:
                # Fallback to 1% capital size
                raw_size = (capital * 0.01) / current_price if current_price > 0 else 0.0
        
        # Bound size by max exposure limits
        max_order_value = capital * sizer.max_exposure_pct
        proposed_value = raw_size * current_price
        if proposed_value > max_order_value:
            raw_size = max_order_value / current_price

        return max(round(raw_size, 4), 0.0)

class RiskRuleEngine:
    @staticmethod
    def check_risk_rules(
        rules: RiskRules,
        portfolio_value: float,
        peak_portfolio_value: float,
        daily_starting_value: float,
        proposed_symbol: str,
        proposed_value: float,
        current_allocations: Dict[str, float], # mapping of symbol to allocation value
        sector_mapping: Dict[str, str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Validates the proposed trade against maximum drawdown, daily losses, asset limits, and sector ceilings.
        """
        # 1. Check Max Drawdown limit
        current_drawdown = 0.0
        if peak_portfolio_value > 0:
            current_drawdown = (peak_portfolio_value - portfolio_value) / peak_portfolio_value
            
        if current_drawdown > rules.max_drawdown_pct:
            return False, f"Portfolio drawdown {current_drawdown:.1%} exceeds limit of {rules.max_drawdown_pct:.1%}."

        # 2. Check Daily Loss limit
        daily_starting = daily_starting_value or portfolio_value
        daily_drawdown = (daily_starting - portfolio_value) / daily_starting if daily_starting > 0 else 0.0
        if daily_drawdown > rules.max_daily_loss_pct:
            return False, f"Portfolio daily drawdown {daily_drawdown:.1%} exceeds limit of {rules.max_daily_loss_pct:.1%}."

        # 3. Check Asset limits
        current_asset_val = current_allocations.get(proposed_symbol, 0.0)
        new_asset_pct = (current_asset_val + proposed_value) / portfolio_value if portfolio_value > 0 else 0.0
        
        asset_limit = rules.asset_limits.get(proposed_symbol, 0.50) # default to max 50% per symbol
        if new_asset_pct > asset_limit:
            return False, f"Order value would exceed concentration limit of {asset_limit:.1%} for {proposed_symbol} (projected {new_asset_pct:.1%})"

        # 4. Check Sector limits
        if sector_mapping and rules.sector_limits:
            target_sector = sector_mapping.get(proposed_symbol, "Unknown")
            if target_sector in rules.sector_limits:
                # Sum positions in this sector
                sector_sum = sum(v for k, v in current_allocations.items() if sector_mapping.get(k) == target_sector)
                new_sector_pct = (sector_sum + proposed_value) / portfolio_value if portfolio_value > 0 else 0.0
                sector_limit = rules.sector_limits[target_sector]
                if new_sector_pct > sector_limit:
                    return False, f"Order value would exceed sector limit of {sector_limit:.1%} for {target_sector} (projected {new_sector_pct:.1%})"

        return True, None

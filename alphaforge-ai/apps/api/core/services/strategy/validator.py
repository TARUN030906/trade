from typing import Tuple, Optional, Set, Dict, List
from .models import StrategyDefinition, PositionSizingType, ConditionOperator

class StrategyValidator:
    @staticmethod
    def validate(strategy: StrategyDefinition) -> Tuple[bool, Optional[str]]:
        """
        Runs advanced semantic validations on the strategy payload, returning (is_valid, error_msg).
        Detects:
          - Circular dependencies in indicators
          - Look-ahead bias or data leakage in rules
          - Missing parameters
          - Invalid indicators
          - Risk constraints violations
        """
        # 1. Base constraints
        if not strategy.instruments:
            return False, "Strategy must target at least one instrument."
        
        if not strategy.timeframes:
            return False, "Strategy must define at least one primary timeframe."

        # 2. Extract defined indicators and detect circular dependencies
        # Let's check if an indicator's parameter references another indicator name.
        adj_list: Dict[str, List[str]] = {}
        indicator_names = {ind.name for ind in strategy.indicators}
        
        # Populate variables set
        defined_vars = {"open", "high", "low", "close", "volume", "regime", "greeks.delta", "greeks.gamma", "greeks.theta", "greeks.vega"}
        for ind in strategy.indicators:
            if not ind.name:
                return False, "All indicator configs must declare a unique name."
            if ind.name in defined_vars:
                return False, f"Indicator name '{ind.name}' conflicts with a built-in variable name."
            defined_vars.add(ind.name)
            
            # Find dependencies in parameters (e.g. custom formula or fast/slow links)
            deps = []
            formula = ind.parameters.get("formula", "")
            if formula:
                # Find all word tokens in formulary
                import re
                tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_\.]*\b", formula)
                for t in tokens:
                    if t in indicator_names:
                        deps.append(t)
            
            # Check properties referencing other indicators
            for val in ind.parameters.values():
                if isinstance(val, str) and val in indicator_names:
                    deps.append(val)
            adj_list[ind.name] = deps

        # 3. Detect Cycles (Circular Dependencies) using Depth First Search
        visited: Dict[str, int] = {} # 0=unvisited, 1=visiting, 2=visited
        for name in indicator_names:
            visited[name] = 0
            
        def has_cycle(node: str) -> bool:
            visited[node] = 1 # Visiting
            for neighbor in adj_list.get(node, []):
                if visited.get(neighbor, 0) == 1:
                    return True
                if visited.get(neighbor, 0) == 0:
                    if has_cycle(neighbor):
                        return True
            visited[node] = 2 # Visited
            return False

        for name in indicator_names:
            if visited[name] == 0:
                if has_cycle(name):
                    return False, f"Circular dependency detected containing indicator: {name}"

        # 4. Validate indicator type support
        supported_types = {"SMA", "EMA", "RSI", "MACD", "ATR", "BOLLINGER_BANDS", "VWAP", "ADX", "STOCHASTIC", "ICHIMOKU", "CUSTOM", "CUSTOM_INDICATOR", "REGIME", "GREEKS"}
        for ind in strategy.indicators:
            if ind.type.upper() not in supported_types:
                return False, f"Unsupported indicator type: '{ind.type}'. Must be one of {supported_types}"

        # 5. Check Entry / Exit rules look-ahead bias and missing parameters
        all_rules = []
        if strategy.entry_rules.rules:
            all_rules.extend(strategy.entry_rules.rules)
        if strategy.exit_rules.indicator_exits:
            all_rules.extend(strategy.exit_rules.indicator_exits)

        for rule in all_rules:
            if not rule.conditions:
                return False, "Each rules list block must contain at least one condition."
            for cond in rule.conditions:
                # Prevent look-ahead bias early (variables ending with _future)
                if cond.indicator_a.endswith("_future") or (cond.indicator_b and cond.indicator_b.endswith("_future")):
                    return False, "Look-ahead bias detected: variables cannot reference future bars."

                # Check indicator_a
                if cond.indicator_a not in defined_vars and not cond.indicator_a.startswith("parameters."):
                    return False, f"Condition indicator_a '{cond.indicator_a}' is not defined. Set up indicator first."
                
                # Check indicator_b
                if cond.indicator_b is not None:
                    if cond.indicator_b not in defined_vars and not cond.indicator_b.startswith("parameters."):
                        return False, f"Condition indicator_b '{cond.indicator_b}' is not defined."
                elif cond.constant_b is None:
                    return False, "Condition must define either indicator_b or constant_b."

        # 6. Check Exit parameters limits
        ex = strategy.exit_rules
        if ex.stop_loss_pct is not None and (ex.stop_loss_pct <= 0 or ex.stop_loss_pct > 1.0):
            return False, "Stop loss percentage must lie in range (0.0, 1.0]."
            
        if ex.target_pct is not None and ex.target_pct <= 0:
            return False, "Take profit target must be positive."
            
        if ex.trailing_pct is not None and (ex.trailing_pct <= 0 or ex.trailing_pct > 1.0):
            return False, "Trailing stop percentage must lie in range (0.0, 1.0]."

        # 7. Check Sizing Rules
        sizer = strategy.position_sizing
        if sizer.value <= 0:
            return False, f"Position sizing value must be positive. Passed: {sizer.value}"
        if sizer.max_exposure_pct <= 0 or sizer.max_exposure_pct > 1.0:
            return False, "Position Sizing max exposure ratio must be in range (0.0, 1.0]."
        if sizer.max_open_positions <= 0:
            return False, "Max open positions limit must be at least 1."

        # 8. Check Risk Rules
        risk = strategy.risk_rules
        if risk.max_daily_loss_pct <= 0 or risk.max_daily_loss_pct > 0.50:
            return False, "Max daily loss limit must be in range (0.0, 0.50]."
        if risk.max_drawdown_pct <= 0 or risk.max_drawdown_pct > 0.50:
            return False, "Max portfolio drawdown limit must be in range (0.0, 0.50]."

        return True, None

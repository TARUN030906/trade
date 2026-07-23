import re
import uuid
import logging
from typing import Dict, Any, List
from .models import (
    StrategyDefinition, 
    IndicatorConfig, 
    EntryRule, 
    ExitRule, 
    RuleConfig, 
    ConditionExpression, 
    ConditionOperator,
    PositionSizing,
    RiskRules
)

logger = logging.getLogger(__name__)

class AIStrategyGenerator:
    @staticmethod
    def parse_natural_language(text: str) -> StrategyDefinition:
        """
        Parses a natural language instruction set to generate a structured StrategyDefinition.
        Supports:
          - Identifying instruments ("AAPL", "BTC", "TSLA")
          - Identifying indicators ("RSI(14)", "SMA(20)", "EMA(50)", "MACD")
          - Extracting crossover / boundary conditions
          - Sizing metrics and stop bounds
        """
        text_lower = text.lower()
        
        # 1. Parse instruments
        instruments = ["AAPL"] # Default fallback
        matches_inst = re.findall(r"\b([A-Z]{3,5})\b", text)
        if matches_inst:
            instruments = list(set([m for m in matches_inst if m not in {"RSI", "SMA", "EMA", "MACD", "ATR", "VWAP", "ADX", "STOP"}]))
        if not instruments:
            instruments = ["AAPL"]
            
        # 2. Parse indicators
        indicators: List[IndicatorConfig] = []
        defined_vars = []
        
        # RSI parser
        rsi_match = re.search(r"rsi\(?(\d+)?\)?", text_lower)
        if rsi_match:
            period = int(rsi_match.group(1)) if rsi_match.group(1) else 14
            indicators.append(IndicatorConfig(name="rsi_1", type="RSI", timeframe="1d", parameters={"period": period}))
            defined_vars.append("rsi_1")
            
        # SMA parser
        sma_match = re.search(r"sma\(?(\d+)?\)?", text_lower)
        if sma_match:
            period = int(sma_match.group(1)) if sma_match.group(1) else 20
            indicators.append(IndicatorConfig(name="sma_1", type="SMA", timeframe="1d", parameters={"period": period}))
            defined_vars.append("sma_1")
            
        # EMA parser
        ema_match = re.search(r"ema\(?(\d+)?\)?", text_lower)
        if ema_match:
            period = int(ema_match.group(1)) if ema_match.group(1) else 50
            indicators.append(IndicatorConfig(name="ema_1", type="EMA", timeframe="1d", parameters={"period": period}))
            defined_vars.append("ema_1")
            
        # MACD parser
        if "macd" in text_lower:
            indicators.append(IndicatorConfig(name="macd_1", type="MACD", timeframe="1d", parameters={}))
            defined_vars.append("macd_1")

        # 3. Create entry conditions
        conditions: List[ConditionExpression] = []
        
        # Build entry conditions based on detected keywords
        if "crossover" in text_lower or "crosses above" in text_lower:
            # e.g. "RSI crossover 30"
            var_a = defined_vars[0] if defined_vars else "close"
            val_b = 30.0
            if "rsi" in text_lower:
                val_b = float(re.search(r"30|50|70", text_lower).group(0)) if re.search(r"30|50|70", text_lower) else 30.0
            conditions.append(ConditionExpression(
                indicator_a=var_a,
                operator=ConditionOperator.CROSSOVER,
                constant_b=val_b
            ))
        elif "crosses below" in text_lower or "crossunder" in text_lower:
            var_a = defined_vars[0] if defined_vars else "close"
            val_b = 70.0
            if "rsi" in text_lower:
                val_b = float(re.search(r"30|50|70", text_lower).group(0)) if re.search(r"30|50|70", text_lower) else 70.0
            conditions.append(ConditionExpression(
                indicator_a=var_a,
                operator=ConditionOperator.CROSSUNDER,
                constant_b=val_b
            ))
        else:
            # Baseline: close > SMA
            var_a = "close"
            var_b = "sma_1" if "sma_1" in defined_vars else "close"
            operator = ConditionOperator.GT
            if var_b != "close":
                conditions.append(ConditionExpression(
                    indicator_a=var_a,
                    operator=operator,
                    indicator_b=var_b
                ))
            else:
                # Absolute baseline
                conditions.append(ConditionExpression(
                    indicator_a="close",
                    operator=ConditionOperator.GT,
                    constant_b=100.0
                ))

        rule_config = RuleConfig(conditions=conditions, logic_gate="AND")
        entry_rule = EntryRule(rules=[rule_config])
        
        # 4. Parse exits (stop loss and take profit)
        sl_pct = 0.02
        tp_pct = 0.05
        
        sl_match = re.search(r"stop\s*loss\s*(?:of)?\s*(\d+)%", text_lower)
        if sl_match:
            sl_pct = float(sl_match.group(1)) / 100.0
            
        tp_match = re.search(r"take\s*profit\s*(?:of)?\s*(\d+)%", text_lower)
        if tp_match:
            tp_pct = float(tp_match.group(1)) / 100.0
            
        exit_rule = ExitRule(
            stop_loss_pct=sl_pct,
            target_pct=tp_pct,
            indicator_exits=[]
        )
        
        # 5. Position Sizing
        sizing = PositionSizing(value=100.0, max_exposure_pct=0.2, max_open_positions=5)
        
        # 6. Risk Rules
        risk = RiskRules(max_daily_loss_pct=0.03, max_drawdown_pct=0.1)

        result_def = StrategyDefinition(
            id=str(uuid.uuid4())[:8],
            name="AI NL Strategy",
            description=f"Generated from NL query: '{text}'",
            version="1.0.0",
            instruments=instruments,
            timeframes=["1d"],
            indicators=indicators,
            entry_rules=entry_rule,
            exit_rules=exit_rule,
            position_sizing=sizing,
            risk_rules=risk,
            parameters={},
            metadata={"nl_prompt": text},
            validation_status="VALID"
        )
        
        return result_def

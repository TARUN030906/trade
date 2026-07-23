import pandas as pd
from typing import Dict, List, Optional
from .models import StrategyDefinition, RuleConfig, EntryRule, ExitRule
from .compiler import StrategyCompiler

class ConditionEngine:
    """
    Evaluates individual logical expressions on a given indicator dataset at a specific bar index.
    """
    @staticmethod
    def evaluate_condition(cond_expr, df: pd.DataFrame, idx: int, params: Dict[str, float]) -> bool:
        eval_fn = StrategyCompiler.compile_condition(cond_expr, params)
        return eval_fn(df, idx)

class SignalEngine:
    """
    Evaluates groups of conditions combined via logical gates (AND/OR) to emit entry and exit signals.
    """
    @staticmethod
    def evaluate_entry_rules(entry: EntryRule, df: pd.DataFrame, idx: int, params: Dict[str, float]) -> bool:
        if not entry.rules:
            return False
            
        # Entry rule sets evaluate using logical group.
        # If any of the entry RuleConfig triggers, we emit an entry signal (OR relationship across rule configs).
        for rule in entry.rules:
            eval_fn = StrategyCompiler.compile_rule_gate(rule, params)
            if eval_fn(df, idx):
                return True
        return False

    @staticmethod
    def evaluate_exit_rules(exit_rules: ExitRule, df: pd.DataFrame, idx: int, params: Dict[str, float]) -> bool:
        if not exit_rules.indicator_exits:
            return False
            
        for rule in exit_rules.indicator_exits:
            eval_fn = StrategyCompiler.compile_rule_gate(rule, params)
            if eval_fn(df, idx):
                return True
        return False

class RuleEngine:
    """
    Unified Orchestrator mapping technical indicators to condition logic trees.
    """
    def __init__(self, strategy: StrategyDefinition):
        self.strategy = strategy
        self.params = strategy.parameters

    def enrich_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Enriches incoming DataFrame with the strategy's technical indicators.
        """
        return StrategyCompiler.calculate_indicators(df, self.strategy)

    def check_entry_signal(self, df: pd.DataFrame, idx: int) -> bool:
        """
        Checks if entry rules trigger at the specified row index.
        """
        return SignalEngine.evaluate_entry_rules(self.strategy.entry_rules, df, idx, self.params)

    def check_exit_signal(self, df: pd.DataFrame, idx: int) -> bool:
        """
        Checks if indicator-based exit rules trigger at the specified row index.
        """
        return SignalEngine.evaluate_exit_rules(self.strategy.exit_rules, df, idx, self.params)

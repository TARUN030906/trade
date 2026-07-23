import re
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Callable
from .models import StrategyDefinition, ConditionExpression, ConditionOperator, RuleConfig

class StrategyCompiler:
    @staticmethod
    def evaluate_custom_formula(df: pd.DataFrame, formula: str) -> pd.Series:
        """
        Evaluate a simple mathematical equation over pandas DataFrame columns.
        E.g. "(close - sma_fast) / atr_slow"
        Supports common arithmetic: +, -, *, /, (, )
        """
        # Sanitization: Ensure formula only contains valid word tokens, spaces, and math symbols
        # to prevent raw arbitrary code execution
        sanitized = re.sub(r"[^a-zA-Z0-9_\.\s\+\-\*\/\(\)]", "", formula)
        
        # Tokenize words to inspect they are valid dataframe columns or constants
        tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_\.]*\b", sanitized)
        
        eval_dict = {}
        for token in tokens:
            # Check if token is a column in df
            if token in df.columns:
                eval_dict[token] = df[token]
            else:
                # Default unknown parameters or tokens to zero to prevent evaluations from throwing
                eval_dict[token] = 0.0

        # Replace tokens safe variables in our local evaluation scope
        # Safe eval using eval_dict as locals
        try:
            # Evaluate using pandas Series operations
            res = eval(sanitized, {"__builtins__": None}, eval_dict)
            if isinstance(res, (int, float)):
                return pd.Series(res, index=df.index)
            return pd.Series(res)
        except Exception:
            return pd.Series(0.0, index=df.index)

    @classmethod
    def calculate_indicators(cls, df: pd.DataFrame, strategy: StrategyDefinition) -> pd.DataFrame:
        """
        Calculates standard indicators (SMA, EMA, RSI, MACD, ATR, Bollinger, VWAP, ADX, STOCH, Ichimoku)
        plus custom User Defined Indicators.
        """
        df = df.copy()
        
        # Enforce typical default columns if missing
        for col in ["open", "high", "low", "close", "volume"]:
            if col not in df.columns:
                df[col] = 0.0

        for ind in strategy.indicators:
            p = ind.parameters
            t = ind.type.upper()
            name = ind.name

            try:
                if t == "SMA":
                    period = int(p.get("period", 14))
                    df[name] = df["close"].rolling(window=period).mean()
                elif t == "EMA":
                    period = int(p.get("period", 14))
                    df[name] = df["close"].ewm(span=period, adjust=False).mean()
                elif t == "RSI":
                    period = int(p.get("period", 14))
                    delta = df["close"].diff()
                    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
                    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
                    rs = gain / (loss + 1e-9)
                    df[name] = 100 - (100 / (1 + rs))
                elif t == "MACD":
                    fast = int(p.get("fast_period", 12))
                    slow = int(p.get("slow_period", 26))
                    signal = int(p.get("signal_period", 9))
                    ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
                    ema_slow = df["close"].ewm(span=slow, adjust=False).mean()
                    df[name] = ema_fast - ema_slow
                    df[f"{name}_signal"] = df[name].ewm(span=signal, adjust=False).mean()
                    df[f"{name}_hist"] = df[name] - df[f"{name}_signal"]
                elif t == "ATR":
                    period = int(p.get("period", 14))
                    h_l = df["high"] - df["low"]
                    h_pc = (df["high"] - df["close"].shift(1)).abs()
                    l_pc = (df["low"] - df["close"].shift(1)).abs()
                    tr = pd.concat([h_l, h_pc, l_pc], axis=1).max(axis=1)
                    df[name] = tr.rolling(window=period).mean()
                elif t == "BOLLINGER_BANDS":
                    period = int(p.get("period", 20))
                    std_dev = float(p.get("std_dev", 2.0))
                    ma = df["close"].rolling(window=period).mean()
                    std = df["close"].rolling(window=period).std()
                    df[name] = ma # Middle band
                    df[f"{name}_upper"] = ma + std_dev * std
                    df[f"{name}_lower"] = ma - std_dev * std
                elif t == "VWAP":
                    pv = (df["close"] + df["high"] + df["low"]) / 3.0 * df["volume"]
                    df[name] = pv.cumsum() / (df["volume"].cumsum() + 1e-9)
                elif t == "ADX":
                    period = int(p.get("period", 14))
                    up_move = df["high"].diff()
                    down_move = df["low"].diff()
                    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
                    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
                    
                    tr = pd.concat([
                        df["high"] - df["low"],
                        (df["high"] - df["close"].shift(1)).abs(),
                        (df["low"] - df["close"].shift(1)).abs()
                    ], axis=1).max(axis=1)
                    
                    atr = tr.rolling(window=period).mean()
                    plus_di = 100.0 * pd.Series(plus_dm).rolling(window=period).mean() / (atr + 1e-9)
                    minus_di = 100.0 * pd.Series(minus_dm).rolling(window=period).mean() / (atr + 1e-9)
                    
                    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-9)
                    df[name] = dx.rolling(window=period).mean()
                elif t == "STOCHASTIC":
                    k_period = int(p.get("k_period", 14))
                    d_period = int(p.get("d_period", 3))
                    low_min = df["low"].rolling(window=k_period).min()
                    high_max = df["high"].rolling(window=k_period).max()
                    df[name] = 100.0 * (df["close"] - low_min) / (high_max - low_min + 1e-9) # %K
                    df[f"{name}_d"] = df[name].rolling(window=d_period).mean() # %D
                elif t == "ICHIMOKU":
                    tenkan_period = int(p.get("tenkan_period", 9))
                    kijun_period = int(p.get("kijun_period", 26))
                    senkou_b_period = int(p.get("senkou_b_period", 52))
                    
                    # Tenkan-sen
                    tenkan_max = df["high"].rolling(window=tenkan_period).max()
                    tenkan_min = df["low"].rolling(window=tenkan_period).min()
                    df[f"{name}_tenkan"] = (tenkan_max + tenkan_min) / 2.0
                    
                    # Kijun-sen
                    kijun_max = df["high"].rolling(window=kijun_period).max()
                    kijun_min = df["low"].rolling(window=kijun_period).min()
                    df[name] = (kijun_max + kijun_min) / 2.0 # Mid line as default
                    df[f"{name}_kijun"] = df[name]
                    
                    # Senkou Span A
                    df[f"{name}_senkou_a"] = ((df[f"{name}_tenkan"] + df[f"{name}_kijun"]) / 2.0).shift(26)
                    
                    # Senkou Span B
                    senkou_b_max = df["high"].rolling(window=senkou_b_period).max()
                    senkou_b_min = df["low"].rolling(window=senkou_b_period).min()
                    df[f"{name}_senkou_b"] = ((senkou_b_max + senkou_b_min) / 2.0).shift(26)
                elif t == "CUSTOM" or t == "CUSTOM_INDICATOR":
                    formula = p.get("formula", "")
                    if formula:
                        df[name] = cls.evaluate_custom_formula(df, formula)
                    else:
                        df[name] = 0.0
                elif t == "REGIME":
                    period = int(p.get("period", 20))
                    ma = df["close"].rolling(window=period).mean()
                    df[name] = np.where(df["close"] > ma, 1, np.where(df["close"] < ma, -1, 0))
                elif t == "GREEKS":
                    greek_key = p.get("greek", "delta")
                    df[name] = df.get(greek_key, 0.0)
                else:
                    df[name] = 0.0
            except Exception as e:
                df[name] = 0.0
                
        # Fill NaNs with defaults to avoid computation crashes
        df = df.fillna(method="bfill").fillna(0.0)
        return df

    @staticmethod
    def compile_condition(cond: ConditionExpression, params: Dict[str, float]) -> Callable[[pd.DataFrame, int], bool]:
        """
        Compiles a declarative condition expression into an executable lambda of type:
        eval_fn(df, i) -> bool
        """
        op = cond.operator
        var_a = cond.indicator_a
        var_b = cond.indicator_b
        const_b = cond.constant_b

        # Resolve parameter placeholders
        def resolve_val(name_str: str, df_ref: pd.DataFrame, idx: int) -> float:
            if name_str.startswith("parameters."):
                key = name_str.split(".")[1]
                return float(params.get(key, 0.0))
            if name_str in df_ref.columns:
                return float(df_ref.iat[idx, df_ref.columns.get_loc(name_str)])
            return 0.0

        if op == ConditionOperator.GT:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) > resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) > const_b
        elif op == ConditionOperator.GTE:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) >= resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) >= const_b
        elif op == ConditionOperator.LT:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) < resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) < const_b
        elif op == ConditionOperator.LTE:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) <= resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) <= const_b
        elif op == ConditionOperator.EQ:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) == resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) == const_b
        elif op == ConditionOperator.NEQ:
            if var_b:
                return lambda df, i: resolve_val(var_a, df, i) != resolve_val(var_b, df, i)
            else:
                return lambda df, i: resolve_val(var_a, df, i) != const_b
        elif op == ConditionOperator.CROSSOVER:
            if var_b:
                return lambda df, i: (i > 0 and 
                                       resolve_val(var_a, df, i) > resolve_val(var_b, df, i) and 
                                       resolve_val(var_a, df, i-1) <= resolve_val(var_b, df, i-1))
            else:
                return lambda df, i: (i > 0 and 
                                       resolve_val(var_a, df, i) > const_b and 
                                       resolve_val(var_a, df, i-1) <= const_b)
        elif op == ConditionOperator.CROSSUNDER:
            if var_b:
                return lambda df, i: (i > 0 and 
                                       resolve_val(var_a, df, i) < resolve_val(var_b, df, i) and 
                                       resolve_val(var_a, df, i-1) >= resolve_val(var_b, df, i-1))
            else:
                return lambda df, i: (i > 0 and 
                                       resolve_val(var_a, df, i) < const_b and 
                                       resolve_val(var_a, df, i-1) >= const_b)
        else:
            return lambda df, i: False

    @classmethod
    def compile_rule_gate(cls, rule: RuleConfig, params: Dict[str, float]) -> Callable[[pd.DataFrame, int], bool]:
        """
        Compiles a logical RuleConfig (with multiple conditions under an AND/OR logic gate).
        """
        eval_fns = [cls.compile_condition(cond, params) for cond in rule.conditions]
        is_or = rule.logic_gate.upper() == "OR"
        
        if is_or:
            return lambda df, i: any(fn(df, i) for fn in eval_fns)
        return lambda df, i: all(fn(df, i) for fn in eval_fns)

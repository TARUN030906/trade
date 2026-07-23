import re
from typing import Dict, Any, Callable
import pandas as pd
from .validator import RuleValidator

class RuleCompiler:
    @classmethod
    def compile(cls, expression: str) -> Callable[[Dict[str, Any]], bool]:
        """
        Compiles an expression string into an executable evaluator.
        The evaluator takes a dictionary representing the current market + indicator
        context and returns True if the condition evaluates to True.
        
        Example expression: "Price > 150 AND RSI(14) < 30"
        Context: {"price": 155.0, "rsi_14": 28.5} -> returns True
        """
        is_valid, error = RuleValidator.validate(expression)
        if not is_valid:
            raise ValueError(f"Invalid condition expression: {error}")

        # Normalize the string expression
        expr = expression.strip()
        
        # We replace logical "AND"/"OR" with python "and"/"or"
        # We replace operators like "crossover" or "crossunder" which need historical context.
        # Note: crossover / crossunder evaluations are compiled by checking historical arrays.
        # To support this cleanly, context can pass both the current step value and the previous step value.
        # We represent previous values in the context as: {var}_prev, e.g. price_prev, rsi_14_prev.

        # Translate "RSI(14)" -> "rsi_14"
        expr = re.sub(r"\brsi\(\s*(\d+)\s*\)", r"rsi_\1", expr, flags=re.IGNORECASE)
        expr = re.sub(r"\bema\(\s*(\d+)\s*\)", r"ema_\1", expr, flags=re.IGNORECASE)
        expr = re.sub(r"\bsma\(\s*(\d+)\s*\)", r"sma_\1", expr, flags=re.IGNORECASE)

        # Standardize logical connective capitalization
        expr = re.sub(r"\bAND\b", "and", expr)
        expr = re.sub(r"\bOR\b", "or", expr)

        # Build crossover replacement helper
        def evaluate_compiled(context: Dict[str, Any]) -> bool:
            # Prepare evaluation namespace map
            # We lowercase all context keys for standard matching
            local_ns = {k.lower(): v for k, v in context.items()}
            
            # Resolve crossover / crossunder logic manually or replace it before python eval
            # Let's inspect the expression for crossovers/crossunders
            # "A CROSSOVER B" -> (A > B and A_prev <= B_prev)
            # "A CROSSUNDER B" -> (A < B and A_prev >= B_prev)
            eval_expr = expr
            
            # Handle CROSSOVER pattern matching: \b(\w+)\s+CROSSOVER\s+([\w\.\d]+)\b
            crossover_matches = re.findall(r"\b([a-zA-Z0-9_]+)\s+CROSSOVER\s+([a-zA-Z0-9_]+)\b", eval_expr, flags=re.IGNORECASE)
            for var_a, var_b in crossover_matches:
                # Replace with corresponding logic string
                # We must fetch values from context. E.g. var_b can be a constant digit or a indicator key
                a_curr = local_ns.get(var_a.lower(), 0.0)
                a_prev = local_ns.get(f"{var_a.lower()}_prev", a_curr)
                
                # Check if var_b is digit
                if var_b.replace(".", "", 1).isdigit():
                    b_curr = float(var_b)
                    b_prev = b_curr
                else:
                    b_curr = local_ns.get(var_b.lower(), 0.0)
                    b_prev = local_ns.get(f"{var_b.lower()}_prev", b_curr)
                
                outcome = (a_curr > b_curr) and (a_prev <= b_prev)
                # Replace this chunk with a boolean string
                orig_str = f"{var_a} CROSSOVER {var_b}"
                # Let's ignore capitalization mismatch by running case-insensitive replacement
                eval_expr = re.sub(re.escape(orig_str), str(outcome), eval_expr, flags=re.IGNORECASE)

            # Handle CROSSUNDER pattern matching
            crossunder_matches = re.findall(r"\b([a-zA-Z0-9_]+)\s+CROSSUNDER\s+([a-zA-Z0-9_]+)\b", eval_expr, flags=re.IGNORECASE)
            for var_a, var_b in crossunder_matches:
                a_curr = local_ns.get(var_a.lower(), 0.0)
                a_prev = local_ns.get(f"{var_a.lower()}_prev", a_curr)
                
                if var_b.replace(".", "", 1).isdigit():
                    b_curr = float(var_b)
                    b_prev = b_curr
                else:
                    b_curr = local_ns.get(var_b.lower(), 0.0)
                    b_prev = local_ns.get(f"{var_b.lower()}_prev", b_curr)
                
                outcome = (a_curr < b_curr) and (a_prev >= b_prev)
                orig_str = f"{var_a} CROSSUNDER {var_b}"
                eval_expr = re.sub(re.escape(orig_str), str(outcome), eval_expr, flags=re.IGNORECASE)

            # Clean and evaluate remaining variables in python expression
            # To do this safely, we replace variables in expr with their values from the local_ns namespace
            # We parse all alphanumeric tokens which are variables:
            tokens_to_sub = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", eval_expr)
            for token in tokens_to_sub:
                token_lower = token.lower()
                if token_lower in {"and", "or", "true", "false", "none"}:
                    continue
                # If there's an exact match in context
                if token_lower in local_ns:
                    val = local_ns[token_lower]
                    if isinstance(val, str):
                        # Surround string types in quotes
                        eval_expr = re.sub(r"\b" + token + r"\b", f"'{val}'", eval_expr)
                    else:
                        eval_expr = re.sub(r"\b" + token + r"\b", str(val), eval_expr)
                else:
                    # In case of missing indicator value, replace it with 0.0 to prevent Syntax/NameError
                    eval_expr = re.sub(r"\b" + token + r"\b", "0.0", eval_expr)

            try:
                # secure eval with no globals and only boolean/numeric values
                return bool(eval(eval_expr, {"__builtins__": None}, {}))
            except Exception as e:
                # If evaluation fails, default to False
                return False

        return evaluate_compiled

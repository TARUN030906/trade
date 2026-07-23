import re
from typing import Tuple, Optional

class RuleValidator:
    # Supported variables, functions, and symbols
    # Allowed symbols: Price, Close, Volume, RSI(p), EMA(p), SMA(p), Sentiment, Regime, IV, PCR, delta, gamma, PnL, Drawdown
    ALLOWED_VARIABLES = {
        "price", "close", "volume", "sentiment", "regime", 
        "iv", "pcr", "delta", "gamma", "pnl", "drawdown"
    }
    
    ALLOWED_OPERATORS = {
        ">", "<", ">=", "<=", "==", "!=", "crossover", "crossunder", "and", "or"
    }

    @classmethod
    def validate(cls, expression: str) -> Tuple[bool, Optional[str]]:
        """
        Validates condition expression syntax, checking parentheses,
        operators, and variable safety bounds.
        """
        if not expression or not expression.strip():
            return False, "Expression cannot be empty."

        # Balance check for parentheses
        open_count = 0
        for char in expression:
            if char == "(":
                open_count += 1
            elif char == ")":
                open_count -= 1
                if open_count < 0:
                    return False, "Mismatched parentheses (extra closing parenthese)."
        if open_count != 0:
            return False, "Mismatched parentheses (missing closing parenthese)."

        # Simple character safety check (only allow digits, letters, operators, spaces, parentheses, commas, quotes)
        safe_pattern = re.compile(r"^[a-zA-Z0-9_\s\(\)\>\<\=\!\,\.\'\"]+$")
        if not safe_pattern.match(expression):
            return False, "Forbidden special characters detected in expression."

        # Verify parsed expression tokens
        normalized = expression.lower()
        
        # Tokenize roughly by spaces, parentheses, operators
        tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_\.]*\b|[><=!]+", normalized)
        for token in tokens:
            # Check if token is numbers, operators, or variables
            if token.replace(".", "", 1).isdigit():
                continue
            if token in cls.ALLOWED_OPERATORS:
                continue
            # If the token is a function call like rsi, ema, sma, or variables
            base_var = token.split(".")[0]
            if base_var not in cls.ALLOWED_VARIABLES and base_var not in {"rsi", "ema", "sma"}:
                # Match suffix patterns like ema_50, sma_20, rsi_14
                if re.match(r"^(ema|sma|rsi)_\d+$", base_var):
                    continue
                # Sentiment text labels like "bullish", "bearish" are allowed in comparisons
                if base_var in {"bullish", "bearish", "neutral"}:
                    continue
                return False, f"Unsupported variable or indicator: '{token}'."

        return True, None

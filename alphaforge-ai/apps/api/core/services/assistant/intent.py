import re
from typing import List, Dict, Any, Tuple

class IntentClassifier:
    """
    Production-grade Intent Classifier for AlphaForge AI Research Assistant.
    Categorizes natural language questions into platform intents and extracts entities.
    """
    
    INTENTS = {
        "Platform Help": [
            r"\b(how do i|how to|menu|platform|settings|workspace|help|guide|show me how|where is)\b"
        ],
        "Portfolio": [
            r"\b(portfolio|ledger|holdings|cash|balance|position|trades|cost basis|paper trading|orders)\b"
        ],
        "Strategy": [
            r"\b(strategy|strategies|monte carlo|optimize|parameter|grid search|versions|revisions)\b"
        ],
        "Backtest Review": [
            r"\b(backtest|backtesting|simulation|historical performance|replay|trades? log)\b"
        ],
        "Risk": [
            r"\b(risk|metrics|va|drawdown|exposure|leverage|margin|beta|sharpe|sortino|analytics)\b"
        ],
        "News": [
            r"\b(news|sentiment|headline|articles|market news|event|earnings|macro)\b"
        ],
        "Alert Explanation": [
            r"\b(alert|alerts|screener|screeners|triggered|occurrence|snooze|acknowledge|continuous monitoring)\b"
        ],
        "Options Analysis": [
            r"\b(option|options|chain|greeks|implied volatility|iv|max pain|pcr|put call ratio|strike)\b"
        ],
        "Regime Explanation": [
            r"\b(regime|market state|expansion|contraction|bullish regime|bearish regime|regime engine)\b"
        ],
        "Pattern Explanation": [
            r"\b(pattern|patterns|double top|double bottom|head and shoulders|engulfing|candle|technical pattern)\b"
        ],
        "Indicator Explanation": [
            r"\b(indicator|indicators|rsi|macd|sma|ema|moving average|bollinger|adx|lookup)\b"
        ],
        "Comparison": [
            r"\b(compare|versus|vs|difference between|compared to|comparison)\b"
        ],
        "Summary": [
            r"\b(summary|summarizes|brief|overview|rundown|state of the market)\b"
        ],
        "Search": [
            r"\b(search|find|lookup|query|retrieve|scan)\b"
        ],
        "Research": [
            r"\b(research|analyze|deep dive|investigate|study|correlation)\b"
        ],
        "Question": [
            r"\b(what is|why did|when will|how much|will the|explain|why)\b"
        ]
    }

    # Common instruments tickers to extract
    TICKER_PATTERN = re.compile(r"\b([A-Z]{3,5}|NIFTY|RELIANCE|INFY)\b")
    
    # Common timeframes to extract
    TIMEFRAME_PATTERN = re.compile(r"\b(1m|5m|15m|30m|1h|4h|1d|daily|weekly|monthly)\b", re.IGNORECASE)

    @classmethod
    def classify(cls, query: str) -> Tuple[str, float, List[str], List[str]]:
        """
        Classifies a user query and extracts relevant instruments and timeframes.
        Returns: (intent, confidence, instruments, timeframes)
        """
        query_lower = query.lower()
        
        # 1. Extaract instruments and timeframes
        instruments = list(set(cls.TICKER_PATTERN.findall(query.upper())))
        
        # Clean up tick keywords that might match tickers
        false_positives = {"RSI", "MACD", "SMA", "EMA", "ADX", "USD", "INR", "BUY", "SELL", "HIGH", "LOW", "VS"}
        instruments = [inst for inst in instruments if inst not in false_positives]
        
        timeframes = list(set(cls.TIMEFRAME_PATTERN.findall(query_lower)))
        
        # 2. Score each intent based on pattern matching
        scores = {}
        for intent, patterns in cls.INTENTS.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, query_lower)
                score += len(matches)
            if score > 0:
                scores[intent] = score
        
        # 3. Determine the best intent
        if not scores:
            # Fallback based on question words
            if any(q in query_lower for q in ["what", "why", "how", "when", "who", "where", "?", "explain"]):
                best_intent = "Question"
                confidence = 0.6
            else:
                best_intent = "General Platform Questions"
                confidence = 0.5
        else:
            # Sort by score descending
            sorted_intents = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            best_intent = sorted_intents[0][0]
            
            # Map "Portfolio", "Strategy", "News", "Risk" to specific sub-intents if needed, 
            # or keep theme consistent. The support list includes:
            # "Market Summary", "Instrument Analysis", "Pattern Explanation", "Indicator Explanation", 
            # "News Summary", "Portfolio Review", "Risk Review", "Backtest Review", 
            # "Strategy Explanation", "Alert Explanation", "Options Analysis", "Regime Explanation", 
            # "Historical Comparison", "General Platform Questions".
            
            # We map our matched internal categories to the official supported questions:
            intent_mapping = {
                "Portfolio": "Portfolio Review",
                "Strategy": "Strategy Explanation",
                "News": "News Summary",
                "Risk": "Risk Review",
                "Backtest Review": "Backtest Review",
                "Alert Explanation": "Alert Explanation",
                "Options Analysis": "Options Analysis",
                "Regime Explanation": "Regime Explanation",
                "Pattern Explanation": "Pattern Explanation",
                "Indicator Explanation": "Indicator Explanation",
                "Comparison": "Historical Comparison",
                "Summary": "Market Summary",
                "Search": "Instrument Analysis" if instruments else "Market Summary",
                "Research": "Instrument Analysis" if instruments else "Market Summary",
                "Question": "Instrument Analysis" if instruments else "General Platform Questions",
                "Platform Help": "General Platform Questions"
            }
            
            best_intent = intent_mapping.get(best_intent, "General Platform Questions")
            
            # Simple confidence model based on score strength
            max_score = sorted_intents[0][1]
            confidence = min(0.5 + (max_score * 0.1), 0.95)
            
        return best_intent, confidence, instruments, timeframes

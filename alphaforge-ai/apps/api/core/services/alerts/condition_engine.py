import time
import logging
from typing import Dict, Any, List, Optional
from .models import ConditionEvaluationResult, ConditionEvaluationStatus, AlertPriority
from .compiler import RuleCompiler

logger = logging.getLogger(__name__)

class ConditionEvaluationEngine:
    @staticmethod
    def construct_context(
        symbol: str, 
        timeframe: str,
        price_feed: Optional[Dict[str, Any]] = None,
        ta_indicators: Optional[Dict[str, Any]] = None,
        news_sentiment: Optional[Dict[str, Any]] = None,
        market_regime: Optional[Dict[str, Any]] = None,
        options_data: Optional[Dict[str, Any]] = None,
        portfolio_state: Optional[Dict[str, Any]] = None,
        strategy_signals: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Gathers and aggregates state variables from all source services
        to build the evaluation context.
        """
        # Baseline defaults
        context = {
            "price": 100.0,
            "price_prev": 100.0,
            "volume": 5000.0,
            "volume_prev": 5000.0,
            "rsi_14": 50.0,
            "rsi_14_prev": 50.0,
            "ema_50": 100.0,
            "ema_50_prev": 100.0,
            "sma_20": 100.0,
            "sma_20_prev": 100.0,
            "sentiment": "neutral",
            "regime": 0,
            "pcr": 1.0,
            "iv": 0.20,
            "delta": 0.50,
            "gamma": 0.05,
            "pnl": 0.0,
            "drawdown": 0.0
        }

        # Override price feed if present
        if price_feed:
            context["price"] = float(price_feed.get("close", price_feed.get("price", context["price"])))
            context["price_prev"] = float(price_feed.get("price_prev", context["price_prev"]))
            context["volume"] = float(price_feed.get("volume", context["volume"]))
            context["volume_prev"] = float(price_feed.get("volume_prev", context["volume_prev"]))

        # Override TA if present
        if ta_indicators:
            for k, v in ta_indicators.items():
                context[k.lower()] = float(v)
                # Map standard variable previous values if supplied
                if f"{k}_prev" in ta_indicators:
                    context[f"{k}_prev".lower()] = float(ta_indicators[f"{k}_prev"])

        # Override News if present
        if news_sentiment:
            # e.g. {"sentiment": "bullish", "score": 0.8}
            context["sentiment"] = news_sentiment.get("sentiment", context["sentiment"]).lower()
            context["sentiment_score"] = float(news_sentiment.get("score", 0.0))

        # Override Regime
        if market_regime:
            context["regime"] = int(market_regime.get("regime", context["regime"]))

        # Override Options Data
        if options_data:
            context["pcr"] = float(options_data.get("pcr", context["pcr"]))
            context["iv"] = float(options_data.get("iv", context["iv"]))
            context["delta"] = float(options_data.get("delta", context["delta"]))
            context["gamma"] = float(options_data.get("gamma", context["gamma"]))

        # Override Portfolio State
        if portfolio_state:
            context["pnl"] = float(portfolio_state.get("pnl", context["pnl"]))
            context["drawdown"] = float(portfolio_state.get("drawdown", context["drawdown"]))

        return context

    @classmethod
    def evaluate(
        cls, 
        rule_id: str, 
        expression: str,
        instruments: List[str], 
        timeframes: List[str],
        evaluation_context: Dict[str, Any],
        priority: AlertPriority = AlertPriority.MEDIUM
    ) -> ConditionEvaluationResult:
        """
        Executes unified condition evaluations across instruments,
        producing a detailed ConditionEvaluationResult with supporting evidence & greeks.
        """
        start_time = time.time()
        
        try:
            # Compile condition expression
            eval_fn = RuleCompiler.compile(expression)
            
            # Evaluate against current aggregated context
            is_triggered = eval_fn(evaluation_context)
            
            status = ConditionEvaluationStatus.TRIGGERED if is_triggered else ConditionEvaluationStatus.EVALUATED
            
            # Collect triggered conditions
            triggered_conds = []
            if is_triggered:
                triggered_conds.append(expression)

            # Build supporting evidence by filtering variables that exist in the expression
            supporting_evidence = {}
            conflicting_evidence = {}
            
            # Identify which variables are mentioned in the expression
            # Example expression: "Price > 150 AND Sentiment == 'BULLISH'"
            # Supporting evidence contains the variable values.
            # Conflicting evidence contains variables that display opposing trends or limits.
            expr_lower = expression.lower()
            for k, v in evaluation_context.items():
                # Don't add structural '_prev' keys to evidence unless referenced
                if "_prev" in k and f"{k}" not in expr_lower:
                    continue
                if k in expr_lower or k.replace("_", "") in expr_lower:
                    supporting_evidence[k] = v

            # Construct conflicting evidence (e.g. regime = Bearish (-1) while price signal is positive,
            # or options PCR > 1.5 signaling extreme bearishness)
            if is_triggered:
                if evaluation_context.get("regime") == -1 and "price" in expr_lower:
                    conflicting_evidence["regime"] = -1
                if evaluation_context.get("pcr", 1.0) > 1.3:
                    conflicting_evidence["pcr"] = evaluation_context["pcr"]
                if evaluation_context.get("drawdown", 0.0) > 0.08:
                    conflicting_evidence["portfolio_drawdown"] = evaluation_context["drawdown"]

            # Calculate confidence level (ranges from 0.0 to 1.0 based on opposing evidence)
            confidence = 1.0
            if conflicting_evidence:
                # Deduct confidence score for each conflicting evidence factor
                confidence = max(0.2, 1.0 - (len(conflicting_evidence) * 0.25))

            return ConditionEvaluationResult(
                rule_id=rule_id,
                instruments=instruments,
                timeframes=timeframes,
                status=status,
                triggered_conditions=triggered_conds,
                supporting_evidence=supporting_evidence,
                conflicting_evidence=conflicting_evidence,
                confidence=float(confidence),
                priority=priority,
                timestamp=time.time(),
                metadata={
                    "evaluation_latency_ms": (time.time() - start_time) * 1000
                }
            )

        except Exception as e:
            logger.error(f"Failing condition evaluation for rule {rule_id}: {str(e)}")
            return ConditionEvaluationResult(
                rule_id=rule_id,
                instruments=instruments,
                timeframes=timeframes,
                status=ConditionEvaluationStatus.FAILED,
                triggered_conditions=[],
                metadata={"error": str(e)}
            )

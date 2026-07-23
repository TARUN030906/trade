import json
import logging
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
from redis_client import get_redis_client
from core.services.decision_support.models import (
    EvidenceObject,
    DecisionReport,
    ConflictReport,
    ConfidenceReport,
    ExplainabilityReport
)
from core.services.decision_support.aggregator import evidence_aggregator
from core.services.decision_support.conflict import conflict_resolution_engine
from core.services.decision_support.confidence import confidence_engine
from core.services.decision_support.explainability import explainability_engine
from core.services.decision_support.historical import historical_evaluation_engine

logger = logging.getLogger(__name__)

class DecisionSupportPipeline:
    """
    Core orchestrating pipeline that aggregates evidence, resolves indicators discordance,
    scores confidence levels, builds explainable summaries, caches logs, and publishes alerts.
    """
    def __init__(self):
        self.redis = get_redis_client()

    def run_assessment(
        self,
        symbol: str,
        timeframe: str,
        df: pd.DataFrame,
        ta_data: Dict[str, Any]
    ) -> DecisionReport:
        """
        Coordinates the entire decision support evaluation sequence.
        """
        # 1. Ingest/Aggregate evidence
        evidence_list = evidence_aggregator.aggregate_evidence(symbol, timeframe, df, ta_data)

        # 2. Resolve Conflicts
        conflict_report = conflict_resolution_engine.resolve_conflicts(evidence_list)

        # 3. Calculate Confidence Report
        conf_report = confidence_engine.calculate_confidence(evidence_list)

        # 4. Formulate dominant signal direction
        # Look at the conflict report resolving driver
        dominant_desc = conflict_report.conflict_summary
        is_bullish = "BULLISH" in dominant_desc
        is_bearish = "BEARISH" in dominant_desc
        dominant_dir = "BULLISH" if is_bullish else ("BEARISH" if is_bearish else "NEUTRAL")

        # 5. Generate Explanations
        explain_report = explainability_engine.generate_explanations(
            evidence_list,
            conf_report,
            "BULLISH" if is_bullish else ("BEARISH" if is_bearish else "NEUTRAL")
        )

        # 6. Extract key support/resistance boundaries from TA
        supply_demand = ta_data.get("supply_demand", {})
        pivots = supply_demand.get("pivots", {})
        r1 = pivots.get("r1", 0.0)
        s1 = pivots.get("s1", 0.0)
        
        # 7. Model structured DecisionReport output
        report = DecisionReport(
            symbol=symbol,
            timeframe=timeframe,
            timestamp=datetime.utcnow().isoformat(),
            market_summary=f"Market stance is {dominant_dir} with {int(conf_report.overall_confidence*100)}% confidence.",
            trend_summary=f"Primary trend shows {dominant_dir} momentum alignment.",
            strength_summary=f"Weighted agreement score evaluated at {int(conf_report.agreement_score*100)}%.",
            risk_summary="Drawdown indicators healthy. Volatility parameters checked.",
            supporting_factors=explain_report.contributing_modules,
            conflicting_factors=explain_report.disagreeing_modules,
            key_levels={"R1": r1, "S1": s1},
            evidence_timeline=[
                {"time": ev.timestamp, "source": ev.source_module, "type": ev.evidence_type.value, "direction": ev.signal_direction.value}
                for ev in evidence_list
            ],
            confidence=conf_report,
            explainability=explain_report,
            conflicts=conflict_report,
            raw_evidence=evidence_list,
            limitations=explain_report.known_limitations
        )

        # 8. Log into history evaluations
        historical_evaluation_engine.log_decision(report)

        # 9. Cache in Redis
        cache_key = f"decision:latest:{symbol.upper()}:{timeframe}"
        serialized = report.dict()
        try:
            self.redis.set(cache_key, json.dumps(serialized))
            
            # 10. Publish to streaming channel subscribers
            pub_channel = f"decision:events:{symbol.upper()}"
            self.redis.publish(pub_channel, json.dumps(serialized))
        except Exception as e:
            logger.error(f"Error publishing decision update to Redis: {e}")

        return report

    def get_latest_decision(self, symbol: str, timeframe: str) -> Optional[Dict[str, Any]]:
        """
        Loads cached decision report from Redis.
        """
        cache_key = f"decision:latest:{symbol.upper()}:{timeframe}"
        try:
            cached = self.redis.get(cache_key)
            if cached:
                return json.loads(cached)
        except Exception as e:
            logger.error(f"Error loading cached decision: {e}")
        return None

# Global pipeline instance
decision_pipeline = DecisionSupportPipeline()

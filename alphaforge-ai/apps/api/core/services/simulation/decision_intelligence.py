from typing import Dict, Any, List
from core.models.digital_twin import SimulationSnapshot

class DecisionIntelligenceEngine:
    """Aggregates simulation results to create recommendations and execute decisions."""

    @staticmethod
    def generate_recommendations(
        snapshots: List[SimulationSnapshot]
    ) -> Dict[str, Any]:
        """Examines multiple simulation outcomes to establish investment profiles."""
        if not snapshots:
            return {
                "recommendation_profile": "NEUTRAL",
                "reasoning": "No simulation records found.",
                "capital_efficiency_score": 1.0,
                "execution_steps": []
            }

        # Average outcomes
        avg_confidence = sum(s.confidence_score for s in snapshots) / len(snapshots)
        
        # Read final allocations from the latest snapshot containing recommendations
        allocations = {}
        for s in snapshots:
            if s.decision_recommendations and "optimal_allocation" in s.decision_recommendations:
                allocations = s.decision_recommendations["optimal_allocation"]
                break

        # Calculate performance factors
        drawdowns = [
            s.risk_metrics.get("percent_drawdown", 0.0) 
            for s in snapshots 
            if s.risk_metrics and "percent_drawdown" in s.risk_metrics
        ]
        max_seen_drawdown = min(drawdowns) if drawdowns else 0.0

        if max_seen_drawdown < -20.0:
            profile = "RISK_AVERSE_HEDGED"
            reasoning = f"Stress testing registers a significant potential drawdown of {max_seen_drawdown}%. Risk hedging required."
            cap_score = 0.65
            steps = ["De-risk 15% equity holdings", "Shift capital allocations to Cash reserves", "Buy index hedge puts options"]
        else:
            profile = "OPPORTUNISTIC_EXPANSION"
            reasoning = "Simulation metrics confirm steady volatility bounds. Expected parameters trend upward."
            cap_score = 0.88
            steps = ["Maximize allocations using Sharpe ratios optimization", "Verify workflow pipelines queue backpressure daily"]

        return {
            "recommendation_profile": profile,
            "reasoning": reasoning,
            "capital_efficiency_score": cap_score,
            "optimal_allocations": allocations,
            "execution_steps": steps,
            "confidence_score": round(avg_confidence, 2)
        }

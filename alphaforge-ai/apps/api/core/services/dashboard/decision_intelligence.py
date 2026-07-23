import logging
from typing import Dict, Any, List
import uuid

logger = logging.getLogger(__name__)

class DecisionIntelligenceEngine:
    """
    Computes professional decision metrics, risk profiles, AI execution scores,
    and formats comprehensive analytical summaries for the CommandCenter.
    """
    def calculate_metrics(
        self,
        portfolio_value: float,
        daily_pnl: float,
        win_rate: float,
        sharpe_ratio: float,
        max_drawdown: float,
        margin_usage_pct: float,
        ai_agreement: float,
        limits_violated: int
    ) -> Dict[str, Any]:
        """
        Derives all key intelligence scores.
        """
        # 1. Risk Score: based on drawdown, margin usage, and limits violated
        risk_score = 0.0
        if max_drawdown > 0.0:
            risk_score += min(max_drawdown * 15, 3.5) # max 3.5
        risk_score += min(margin_usage_pct * 4, 2.5) # max 2.5
        risk_score += min(limits_violated * 2, 4.0) # max 4.0
        risk_score = round(max(min(risk_score, 10.0), 1.0), 1)

        # 2. Portfolio Health Score: starts at 100, penalized by risk, drawdown, and bad rules
        health_score = 100.0 - (risk_score * 5.0) - (max_drawdown * 100.0) - (limits_violated * 10.0)
        health_score = int(max(min(health_score, 100.0), 10.0))

        # 3. AI Confidence Score: directly mapped from model alignment / agreement
        ai_confidence_score = int(round(ai_agreement * 100.0))

        # 4. Trading Discipline Score: penalized by limits violated and low win-rates
        discipline_score = 100 - (limits_violated * 15)
        if win_rate < 0.5:
            discipline_score -= int((0.5 - win_rate) * 100.0)
        discipline_score = int(max(min(discipline_score, 100.0), 10.0))

        # 5. Capital Allocation Score: based on cash positioning and target margin usages
        # Ideal margin usage is around 30%-50%
        allocation_score = 100
        if margin_usage_pct > 0.6:
            allocation_score -= int((margin_usage_pct - 0.6) * 100.0)
        elif margin_usage_pct < 0.15:
            allocation_score -= int((0.15 - margin_usage_pct) * 100.0)
        allocation_score = int(max(min(allocation_score, 100.0), 10.0))

        # 6. Actionable recommendations
        recommendations = []
        if risk_score > 6.0:
            recommendations.append({
                "id": "rec_risk_1",
                "severity": "CRITICAL",
                "message": "Risk limits exceeded. Reduce leverage or close highest drawdown positions."
            })
        if allocation_score < 70:
            recommendations.append({
                "id": "rec_alloc_1",
                "severity": "WARNING",
                "message": "Sub-optimal margin usage. Rebalance capital allocations to active strategies."
            })
        if ai_confidence_score > 80 and risk_score < 4.0:
            recommendations.append({
                "id": "rec_opp_1",
                "severity": "INFO",
                "message": f"AI models show high agreement ({ai_confidence_score}%). Consider scaling position sizes in conforming sectors."
            })

        # Default fallback recommendations if empty
        if not recommendations:
            recommendations.append({
                "id": "rec_info_1",
                "severity": "INFO",
                "message": "Maintained steady discipline. Monitor active alerts and news sentiment shifts."
            })

        # 7. Summaries
        daily_summary = self._generate_daily_summary(health_score, daily_pnl, risk_score)
        weekly_summary = self._generate_weekly_summary(health_score, win_rate, sharpe_ratio)

        return {
            "portfolio_health_score": health_score,
            "risk_score": risk_score,
            "ai_confidence_score": ai_confidence_score,
            "trading_discipline_score": discipline_score,
            "capital_allocation_score": allocation_score,
            "actionable_recommendations": recommendations,
            "daily_summary": daily_summary,
            "weekly_summary": weekly_summary
        }

    def _generate_daily_summary(self, health: int, pnl: float, risk: float) -> str:
        status = "Robust" if health > 75 else "Vulnerable"
        pnl_direction = "gain" if pnl >= 0 else "decline"
        return f"Portfolio health remains {status} at {health}. The daily operations saw a net {pnl_direction} of ${abs(pnl):,.2f} under a risk factor score of {risk}/10."

    def _generate_weekly_summary(self, health: int, win_rate: float, sharpe: float) -> str:
        return f"Weekly performance evaluation highlights stable conditions. Sharpe ratio is calculated at {sharpe} with a average trading win rate of {round(win_rate * 100.0, 1)}%. Portfolio health score stands at {health}."

decision_intelligence_engine = DecisionIntelligenceEngine()

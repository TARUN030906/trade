import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from core.models.personal_ai_coach import (
    BehaviorIntelligenceSnapshot,
    CoachingSession,
    ProgressMetric,
    TradingJournal
)
from core.models.trading import Trade
from core.services.coach.behavior_analysis import BehaviorAnalysisEngine
from core.services.coach.psychology_analysis import PsychologyAnalysisEngine
from core.services.coach.mistake_detection import MistakeDetectionEngine
from core.services.coach.learning_recommender import LearningRecommendationEngine
from core.services.coach.goal_recommender import GoalRecommendationEngine
from core.services.coach.cache import BehaviorCache

logger = logging.getLogger(__name__)

class CoachingSessionManager:
    @staticmethod
    async def generate_coaching_snapshot(
        db: AsyncSession,
        user_id: uuid.UUID,
        period: str = "WEEKLY"
    ) -> BehaviorIntelligenceSnapshot:
        """
        Synthesize raw analytics, emotional patterns, and execution mistakes
        into a single immutable BehaviorIntelligenceSnapshot.
        """
        logger.info(f"Generating behavior snapshot ({period}) for user {user_id}")
        
        # 1. Run behavior analysis
        days_lookback = 14 if period == "WEEKLY" else (30 if period == "MONTHLY" else 3)
        b_metrics = await BehaviorAnalysisEngine.analyze_behavior(db, user_id, days=days_lookback)
        
        # 2. Run psychology analysis
        p_metrics = await PsychologyAnalysisEngine.analyze_psychology(db, user_id, days=days_lookback)
        
        # 3. Retrieve recent trades for mistake detection
        from core.models.trading import PaperAccount
        acc_stmt = select(PaperAccount).where(PaperAccount.user_id == user_id)
        acc_res = await db.execute(acc_stmt)
        accounts = acc_res.scalars().all()
        trades = []
        if accounts:
            acc_ids = [a.id for a in accounts]
            cutoff_date = datetime.utcnow() - timedelta(days=days_lookback)
            trades_stmt = (
                select(Trade)
                .where(Trade.account_id.in_(acc_ids))
                .where(Trade.executed_at >= cutoff_date)
                .order_by(Trade.executed_at.asc())
            )
            t_res = await db.execute(trades_stmt)
            trades = list(t_res.scalars().all())
            
        # 4. Run mistake detection
        mistakes = await MistakeDetectionEngine.detect_mistakes(db, user_id, trades)
        
        # 5. Extract scores
        discipline = b_metrics["trading_discipline_score"]
        risk = b_metrics["risk_management_score"]
        entry = b_metrics["entry_quality_score"]
        exit_q = b_metrics["exit_quality_score"]
        sizing = b_metrics["position_sizing_score"]
        emotional = p_metrics["emotional_stability_score"]
        
        # Compile lists
        patterns = b_metrics["behavioral_patterns_detected"]
        for p in p_metrics["detected_pitfalls"]:
            patterns.append(f"Pitfall: {p['pitfall']} (Severity: {p['severity']})")
        for m in mistakes:
            patterns.append(f"Mistake: {m['type']} - {m['description']}")
            
        strengths = b_metrics["top_strengths"]
        if emotional > 80.0:
            strengths.append("Emotional poise: Remaining calm during high volatility sessions")
            
        opportunities = b_metrics["improvement_opportunities"]
        for m in mistakes:
            opportunities.append(f"Remedy {m['type']}: {m['remedy']}")
            
        # 6. Recommendation Engines
        scores_payload = {
            "trading_discipline_score": discipline,
            "risk_management_score": risk,
            "entry_quality_score": entry,
            "exit_quality_score": exit_q,
            "position_sizing_score": sizing,
            "emotional_stability_score": emotional
        }
        recommended_topics = LearningRecommendationEngine.recommend_learning(scores_payload)
        topic_titles = [c["title"] for c in recommended_topics]
        
        # Determine progress trends from previous snapshot
        prev_stmt = (
            select(BehaviorIntelligenceSnapshot)
            .where(BehaviorIntelligenceSnapshot.user_id == user_id)
            .order_by(desc(BehaviorIntelligenceSnapshot.timestamp))
            .limit(1)
        )
        prev_res = await db.execute(prev_stmt)
        prev_snap = prev_res.scalars().first()
        
        progress_trend = "Initial Baseline Established."
        if prev_snap:
            diff = discipline - prev_snap.trading_discipline_score
            if abs(diff) > 2.0:
                progress_trend = f"Discipline score {'improved' if diff > 0 else 'declined'} by {round(abs(diff), 1)} points compared to previous period."
            else:
                progress_trend = "Performance remaining stable. Steady execution patterns."
                
        # 7. Write AI commentary / Coaching summary
        coaching_summary = f"Summary of execution: Sizing is at {sizing}%, and entry precision is at {entry}%. "
        if mistakes:
            coaching_summary += f"We flagged {len(mistakes)} core execution mistake(s) (e.g. {mistakes[0]['type']}). "
        else:
            coaching_summary += "Excellent discipline and compliance observed - no major execution errors logged."
            
        # 8. Store immutable snapshot
        snapshot = BehaviorIntelligenceSnapshot(
            user_id=user_id,
            analysis_period=period,
            trading_discipline_score=discipline,
            risk_management_score=risk,
            entry_quality_score=entry,
            exit_quality_score=exit_q,
            position_sizing_score=sizing,
            emotional_stability_score=emotional,
            behavioral_patterns_detected=patterns,
            top_strengths=strengths,
            improvement_opportunities=opportunities,
            recommended_learning_topics=topic_titles,
            coaching_summary=coaching_summary,
            progress_trend=progress_trend,
            timestamp=datetime.utcnow()
        )
        db.add(snapshot)
        
        # 9. Also log daily progress metrics for visualization
        for cat, val in scores_payload.items():
            pm = ProgressMetric(
                user_id=user_id,
                category=cat.replace("_score", ""),
                score=val,
                metric_date=datetime.utcnow()
            )
            db.add(pm)
            
        await db.commit()
        await db.refresh(snapshot)
        
        # 10. Cache snapshot in Redis
        await BehaviorCache.cache_snapshot(user_id, snapshot)
        
        return snapshot

    @staticmethod
    async def create_coaching_session(
        db: AsyncSession,
        user_id: uuid.UUID,
        session_type: str = "DAILY"
    ) -> CoachingSession:
        """
        Pull latest snapshot metrics, generate action items, and store coaching sessions.
        """
        # Fetch latest snapshot
        stmt = (
            select(BehaviorIntelligenceSnapshot)
            .where(BehaviorIntelligenceSnapshot.user_id == user_id)
            .order_by(desc(BehaviorIntelligenceSnapshot.timestamp))
            .limit(1)
        )
        res = await db.execute(stmt)
        snapshot = res.scalars().first()
        
        if not snapshot:
            snapshot = await CoachingSessionManager.generate_coaching_snapshot(db, user_id, period=session_type)
            
        summary = (
            f"Here is your AI coaching review for today. "
            f"Your risk management score is currently {snapshot.risk_management_score}/100 and your emotional stability is {snapshot.emotional_stability_score}/100. "
            f"Focus on the recommended learning: {', '.join(snapshot.recommended_learning_topics[:2])}."
        )
        
        action_items = []
        for opp in snapshot.improvement_opportunities[:3]:
            action_items.append({"task": opp, "status": "PENDING"})
            
        session = CoachingSession(
            user_id=user_id,
            type=session_type,
            summary=summary,
            action_items=action_items,
            session_date=datetime.utcnow()
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
        # Post event to Redis event bus
        from redis_client import get_redis_pool
        from redis.asyncio import Redis
        import json
        
        pool = get_redis_pool()
        redis_conn = Redis(connection_pool=pool)
        try:
            event_payload = {
                "user_id": str(user_id),
                "session_id": str(session.id),
                "timestamp": session.session_date.isoformat(),
                "summary": summary
            }
            await redis_conn.publish("coach:channel:session_ready", json.dumps(event_payload))
        except Exception as e:
            logger.error(f"Event publication failed: {e}")
        finally:
            await redis_conn.aclose()
            
        return session

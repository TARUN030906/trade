import pandas as pd
from datetime import datetime
from typing import Optional, List, Dict, Any

from core.services.regime.models import RegimeSnapshot, MarketRegimeType, TransitionState
from core.services.regime.features import feature_extraction_engine
from core.services.regime.classifier import regime_classifier
from core.services.regime.fusion import evidence_fusion_engine
from core.services.regime.transitions import transition_detector
from core.services.regime.timeline import regime_timeline_manager

class MarketRegimeService:
    """
    Main coordinator implementing the Market Regime Ingestion and Intelligence pipeline.
    """
    def evaluate_regime(
        self, 
        instrument: str, 
        timeframe: str, 
        df: pd.DataFrame, 
        news_sentiment: float = 0.0
    ) -> RegimeSnapshot:
        """
        Coordinates feature extraction, classification, evidence fusion, and transition tracking
        to generate and persist a unified Market Regime snapshot.
        """
        # 1. Fetch previous state
        prev_snapshot = regime_timeline_manager.get_latest_snapshot(instrument, timeframe)
        prev_regime = prev_snapshot.current_regime if prev_snapshot else None
        
        # 2. Extract features
        features = feature_extraction_engine.extract_features(df, news_sentiment)
        
        # 3. Classify baseline regime
        base_regime, base_supporting, base_conflicting = regime_classifier.classify(features)
        
        # 4. Compute confidence & aggregate evidence via fusion
        confidence, fusion_supporting, fusion_conflicting = evidence_fusion_engine.compute_confidence(features, base_regime)
        
        # Merge reasons
        supporting_evidence = list(set(base_supporting + fusion_supporting))
        conflicting_evidence = list(set(base_conflicting + fusion_conflicting))
        
        # 5. Detect transitions
        state_transition = transition_detector.detect_transition(prev_regime, base_regime)
        
        # 6. Set timeframes
        now_str = datetime.utcnow().isoformat()
        if prev_snapshot and prev_regime == base_regime:
            regime_start_time = prev_snapshot.regime_start_time
        else:
            regime_start_time = now_str
            
        # 7. Create Snapshot
        snapshot = RegimeSnapshot(
            instrument=instrument,
            timeframe=timeframe,
            current_regime=base_regime,
            confidence=confidence,
            supporting_evidence=supporting_evidence,
            conflicting_evidence=conflicting_evidence,
            transition_state=state_transition,
            regime_start_time=regime_start_time,
            last_update_time=now_str,
            feature_summary=features
        )
        
        # 8. Logs & Persistence (SQLite & Redis cache / pubsub)
        regime_timeline_manager.save_snapshot(snapshot, prev_regime)
        
        return snapshot

# Global coordinator instance
market_regime_service = MarketRegimeService()

from typing import Optional
from core.services.regime.models import MarketRegimeType, TransitionState

class TransitionDetector:
    """
    Detects transition state changes between previous and newly classified market regimes.
    """
    def detect_transition(self, prev_regime: Optional[MarketRegimeType], new_regime: MarketRegimeType) -> TransitionState:
        if prev_regime is None or prev_regime == new_regime:
            return TransitionState.STABLE

        # UPTREND / DOWNTREND WEAKENING OR ACCELERATION
        if prev_regime in (MarketRegimeType.WEAK_UPTREND, MarketRegimeType.SIDEWAYS, MarketRegimeType.RANGE_BOUND) and new_regime == MarketRegimeType.STRONG_UPTREND:
            return TransitionState.TREND_ACCELERATION
            
        if prev_regime == MarketRegimeType.STRONG_UPTREND and new_regime in (MarketRegimeType.WEAK_UPTREND, MarketRegimeType.SIDEWAYS, MarketRegimeType.RANGE_BOUND):
            return TransitionState.TREND_WEAKENING

        # RANGE TO TREND
        if prev_regime in (MarketRegimeType.SIDEWAYS, MarketRegimeType.RANGE_BOUND, MarketRegimeType.LOW_VOLATILITY) and new_regime in (MarketRegimeType.STRONG_UPTREND, MarketRegimeType.STRONG_DOWNTREND, MarketRegimeType.BREAKOUT_PHASE, MarketRegimeType.BREAKDOWN_PHASE):
            return TransitionState.RANGE_TO_TREND

        # TREND TO RANGE
        if prev_regime in (MarketRegimeType.STRONG_UPTREND, MarketRegimeType.STRONG_DOWNTREND) and new_regime in (MarketRegimeType.SIDEWAYS, MarketRegimeType.RANGE_BOUND, MarketRegimeType.LOW_VOLATILITY):
            return TransitionState.TREND_TO_RANGE

        # VOLATILITY EXPANSION / COMPRESSION
        if prev_regime in (MarketRegimeType.LOW_VOLATILITY, MarketRegimeType.SIDEWAYS) and new_regime == MarketRegimeType.HIGH_VOLATILITY:
            return TransitionState.VOLATILITY_EXPANSION
            
        if prev_regime == MarketRegimeType.HIGH_VOLATILITY and new_regime in (MarketRegimeType.LOW_VOLATILITY, MarketRegimeType.SIDEWAYS, MarketRegimeType.RANGE_BOUND):
            return TransitionState.VOLATILITY_COMPRESSION

        # MOMENTUM SHIFTS
        bullish_group = (MarketRegimeType.STRONG_UPTREND, MarketRegimeType.WEAK_UPTREND, MarketRegimeType.BREAKOUT_PHASE, MarketRegimeType.RECOVERY)
        bearish_group = (MarketRegimeType.STRONG_DOWNTREND, MarketRegimeType.WEAK_DOWNTREND, MarketRegimeType.BREAKDOWN_PHASE, MarketRegimeType.CORRECTION)
        
        if prev_regime in bullish_group and new_regime in bearish_group:
            return TransitionState.MOMENTUM_SHIFT
            
        if prev_regime in bearish_group and new_regime in bullish_group:
            return TransitionState.MOMENTUM_SHIFT

        # RISK ON / RISK OFF REGIME CHANGES
        if prev_regime == MarketRegimeType.RISK_ON and new_regime == MarketRegimeType.RISK_OFF:
            return TransitionState.RISK_REGIME_CHANGE
            
        if prev_regime == MarketRegimeType.RISK_OFF and new_regime == MarketRegimeType.RISK_ON:
            return TransitionState.RISK_REGIME_CHANGE

        return TransitionState.RISK_REGIME_CHANGE

transition_detector = TransitionDetector()

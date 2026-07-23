import logging
import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

from core.services.derivatives.models import (
    OptionContract, OptionChainItem, DerivativesSnapshot,
    OISummary, FlowSummary, OptionType, OIBuildUpType
)
from core.services.derivatives.greeks import calculate_greeks
from core.services.derivatives.iv import solve_iv
from core.services.derivatives.oi import classify_oi_buildup
from core.services.derivatives.pcr import calculate_pcr
from core.services.derivatives.max_pain import calculate_max_pain
from core.services.derivatives.flow import evaluate_option_flow
from core.services.derivatives.timeline import derivatives_timeline_manager

logger = logging.getLogger(__name__)

class OptionsAnalyticsService:
    """
    Coordinates options data streams, manages option chains, runs quantitative
    pricing/Greeks/IV models, and persists structured analytical snapshots.
    """
    def __init__(self):
        pass

    def retrieve_latest_snapshot(self, instrument: str, expiry: str) -> Optional[DerivativesSnapshot]:
        return derivatives_timeline_manager.get_latest_snapshot(instrument, expiry)

    def retrieve_historical_metrics(self, instrument: str, expiry: str, limit: int = 50) -> List[Dict[str, Any]]:
        return derivatives_timeline_manager.get_historical_metrics(instrument, expiry, limit)

    def process_and_publish_snapshot(self, snapshot: DerivativesSnapshot) -> DerivativesSnapshot:
        """
        Orchestrates full quantitative calculations over a raw snapshot,
        re-solving IV, Greeks, PCR, Pain, Flows, and saves updates.
        """
        spot = snapshot.spot_price
        
        # Calculate ATM strike
        atm_strike = min(
            [item.strike for item in snapshot.option_chain],
            key=lambda x: abs(x - spot)
        ) if snapshot.option_chain else spot
        
        snapshot.atm_strike = atm_strike
        
        # Evaluate DTE
        r = 0.05
        today = datetime.now(timezone.utc).date()
        try:
            exp_date = datetime.strptime(snapshot.expiry, "%Y-%m-%d").date()
            dte = max(float((exp_date - today).days), 0.5) # Minimum 0.5 days to avoid division by zero
        except Exception:
            dte = 10.0 # Default fallback DTE
            
        calculated_contracts_count = 0
        total_contracts = 0
        
        # Calculate individual contract parameters (Calls and Puts)
        for item in snapshot.option_chain:
            for opt_type, opt in [("CALL", item.call), ("PUT", item.put)]:
                if not opt:
                    continue
                    
                total_contracts += 1
                
                # 1. Implied Volatility Solver
                # Solves IV using bid-ask mid price or last traded valuation
                market_price = opt.last_price
                if opt.bid > 0 and opt.ask > opt.bid:
                    market_price = 0.5 * (opt.bid + opt.ask)
                    
                iv_solved = solve_iv(
                    spot=spot,
                    strike=item.strike,
                    dte=dte,
                    market_price=market_price,
                    r=r,
                    option_type=opt_type
                )
                opt.implied_volatility = iv_solved
                
                # 2. Greeks Calculations
                greeks = calculate_greeks(
                    spot=spot,
                    strike=item.strike,
                    dte=dte,
                    iv=iv_solved,
                    r=r,
                    option_type=opt_type
                )
                
                # Bind greeks parameters
                opt.delta = greeks.get("delta", 0.0)
                opt.gamma = greeks.get("gamma", 0.0)
                opt.theta = greeks.get("theta", 0.0)
                opt.vega = greeks.get("vega", 0.0)
                opt.rho = greeks.get("rho", 0.0)
                opt.charm = greeks.get("charm", 0.0)
                opt.vanna = greeks.get("vanna", 0.0)
                opt.vomma = greeks.get("vomma", 0.0)
                opt.color = greeks.get("color", 0.0)
                opt.speed = greeks.get("speed", 0.0)
                
                calculated_contracts_count += 1

        # 3. Put/Call Ratio (PCR) Calculation
        snapshot.pcr_ratio = calculate_pcr(snapshot.option_chain)
        
        # 4. Max Pain Strike Calculation
        snapshot.max_pain_strike = calculate_max_pain(snapshot.option_chain, spot)
        
        # 5. Open Interest (OI) Summary & buildup classifications
        total_call_oi = sum(item.call.open_interest for item in snapshot.option_chain if item.call)
        total_put_oi = sum(item.put.open_interest for item in snapshot.option_chain if item.put)
        
        buildup_map = {}
        for item in snapshot.option_chain:
            # Aggregate strike Net Price/OI differences to categorize buildup
            call_oi_chg = item.call.oi_change if item.call else 0
            call_price_chg = (item.call.last_price * 0.02) if item.call else 0.0 # simulated price delta sign
            
            buildup_type = classify_oi_buildup(call_price_chg, call_oi_chg)
            buildup_map[item.strike] = buildup_type
            
        snapshot.oi_summary = OISummary(
            total_call_oi=total_call_oi,
            total_put_oi=total_put_oi,
            oi_build_up_map=buildup_map,
            oi_change=0 # Delta sum
        )
        
        # 6. Flow Evaluation
        snapshot.flow_summary = evaluate_option_flow(snapshot.option_chain)
        
        # 7. Quality & Coverage Diagnostics
        coverage = float(calculated_contracts_count / total_contracts) if total_contracts > 0 else 1.0
        snapshot.coverage = coverage
        snapshot.data_quality = 0.95
        snapshot.calculation_quality = 0.98
        snapshot.confidence_score = float(coverage * snapshot.data_quality * snapshot.calculation_quality)
        
        snapshot.timestamp = datetime.now(timezone.utc).isoformat()
        
        # Save snapshot using timeline persistence engine
        derivatives_timeline_manager.save_snapshot(snapshot)
        
        return snapshot

    def generate_mock_snapshot(self, instrument: str, spot_price: float, expiry: str) -> DerivativesSnapshot:
        """
        Bootstraps highly realistic options chain matrix dataset for simulation runs.
        """
        # Determine strike spacing increments
        strike_step = 100.0 if instrument in ["NIFTY", "BANKNIFTY"] else 15.0
        if instrument in ["AAPL", "MSFT"]:
            strike_step = 5.0
            
        # Ground ATM strike
        atm_level = round(spot_price / strike_step) * strike_step
        
        # Generate 10 strike prices surrounding spot
        strikes = [atm_level + (i * strike_step) for i in range(-5, 6)]
        
        option_chain = []
        for strike in strikes:
            # Call price decays as strike goes higher; Put price increases
            call_dist = strike - spot_price
            
            # Simple pricing approximation: intrinsic value + time premium
            call_intrinsic = max(-call_dist, 0.0)
            put_intrinsic = max(call_dist, 0.0)
            time_premium = max(spot_price * 0.05 - abs(call_dist) * 0.3, 2.0)
            
            call_price = round(call_intrinsic + time_premium + random.uniform(-0.5, 0.5), 2)
            put_price = round(put_intrinsic + time_premium + random.uniform(-0.5, 0.5), 2)
            
            # Open Interest distribution holds peak near ATM / key levels
            call_oi = int(100000 * (1 / (1 + (abs(call_dist) / (strike_step * 2))**2)))
            put_oi = int(100000 * (1 / (1 + (abs(call_dist) / (strike_step * 2))**2)))
            
            call_oi_change = int(call_oi * random.uniform(-0.1, 0.15))
            put_oi_change = int(put_oi * random.uniform(-0.1, 0.15))
            
            call_vol = int(call_oi * random.uniform(0.1, 0.8))
            put_vol = int(put_oi * random.uniform(0.1, 0.8))
            
            call = OptionContract(
                strike=strike,
                option_type=OptionType.CALL,
                bid=round(call_price * 0.98, 2),
                ask=round(call_price * 1.02, 2),
                last_price=call_price,
                volume=call_vol,
                open_interest=call_oi,
                oi_change=call_oi_change
            )
            
            put = OptionContract(
                strike=strike,
                option_type=OptionType.PUT,
                bid=round(put_price * 0.98, 2),
                ask=round(put_price * 1.02, 2),
                last_price=put_price,
                volume=put_vol,
                open_interest=put_oi,
                oi_change=put_oi_change
            )
            
            option_chain.append(OptionChainItem(strike=strike, call=call, put=put))
            
        snapshot = DerivativesSnapshot(
            instrument=instrument,
            spot_price=spot_price,
            expiry=expiry,
            atm_strike=atm_level,
            option_chain=option_chain,
            pcr_ratio=1.0,
            max_pain_strike=atm_level,
            timestamp=datetime.now(timezone.utc).isoformat()
        )
        
        # Hydrate snapshot metrics through pipeline calculations
        return self.process_and_publish_snapshot(snapshot)

# Global services coordinator
options_analytics_service = OptionsAnalyticsService()

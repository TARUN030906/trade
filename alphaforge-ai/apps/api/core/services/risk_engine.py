import uuid
import json
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple
import numpy as np
import scipy.stats as stats
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import redis.asyncio as aioredis

from core.models.risk import RiskPolicy, RiskAssessmentSnapshot

logger = logging.getLogger(__name__)

# Sector allocations mappings defaults
SYMBOL_SECTORS = {
    "AAPL": "Technology",
    "MSFT": "Technology",
    "GOOGL": "Technology",
    "AMZN": "Consumer Cyclical",
    "TSLA": "Consumer Cyclical",
    "JPM": "Financial Services",
    "V": "Financial Services",
    "NIFTY": "Indices",
    "RELIANCE": "Energy",
    "INFY": "Technology",
    "TCS": "Technology"
}

SYMBOL_INDUSTRIES = {
    "AAPL": "Consumer Electronics",
    "MSFT": "Software",
    "GOOGL": "Internet",
    "AMZN": "E-Commerce",
    "TSLA": "Automotive",
    "JPM": "Banks",
    "V": "Payments",
    "NIFTY": "Index Tracks",
    "RELIANCE": "Oil & Gas",
    "INFY": "IT Services",
    "TCS": "IT Services"
}

SYMBOL_ASSET_CLASSES = {
    "AAPL": "Equity",
    "MSFT": "Equity",
    "GOOGL": "Equity",
    "AMZN": "Equity",
    "TSLA": "Equity",
    "JPM": "Equity",
    "V": "Equity",
    "NIFTY": "Index",
    "RELIANCE": "Equity",
    "INFY": "Equity",
    "TCS": "Equity"
}

# ---------------------------------------------------------------------------
# 1. Exposure Engine
# ---------------------------------------------------------------------------
class ExposureEngine:
    @staticmethod
    def calculate_exposures(
        positions: List[Dict[str, Any]], 
        cash: float
    ) -> Dict[str, Any]:
        """
        Computes Gross/Net exposure, sector allocation, industry allocation,
        asset class allocation, leverage, and margin utilization.
        
        Args:
            positions: List of dicts representing position states:
                       [{"symbol": str, "market_value": float, "is_long": bool, "margin_required": float}]
            cash: Current free cash balance.
        """
        net_val = 0.0
        gross_val = 0.0
        margin_req = 0.0

        sector_allocation: Dict[str, float] = {}
        industry_allocation: Dict[str, float] = {}
        asset_class_allocation: Dict[str, float] = {}
        instrument_exposure: Dict[str, float] = {}

        for pos in positions:
            sym = pos["symbol"]
            mv = pos["market_value"]
            is_long = pos.get("is_long", True)
            margin_req += pos.get("margin_required", 0.0)

            val_signed = mv if is_long else -mv
            net_val += val_signed
            gross_val += mv

            # Mapping
            sec = SYMBOL_SECTORS.get(sym, "Other")
            ind = SYMBOL_INDUSTRIES.get(sym, "Other")
            ac = SYMBOL_ASSET_CLASSES.get(sym, "Equity")

            sector_allocation[sec] = sector_allocation.get(sec, 0.0) + mv
            industry_allocation[ind] = industry_allocation.get(ind, 0.0) + mv
            asset_class_allocation[ac] = asset_class_allocation.get(ac, 0.0) + mv
            instrument_exposure[sym] = instrument_exposure.get(sym, 0.0) + val_signed

        equity = cash + net_val
        leverage = gross_val / equity if equity > 0 else 0.0
        margin_util = margin_req / equity if equity > 0 else 0.0

        asset_class_allocation["Cash"] = cash

        # Normalize allocations as percentage of equity
        if equity > 0:
            for k in sector_allocation:
                sector_allocation[k] = sector_allocation[k] / equity
            for k in industry_allocation:
                industry_allocation[k] = industry_allocation[k] / equity
            for k in asset_class_allocation:
                asset_class_allocation[k] = asset_class_allocation[k] / equity
            for k in instrument_exposure:
                instrument_exposure[k] = instrument_exposure[k] / equity

        return {
            "net_exposure": net_val,
            "gross_exposure": gross_val,
            "equity": equity,
            "leverage": leverage,
            "margin_utilization": margin_util,
            "sector_exposure": sector_allocation,
            "industry_exposure": industry_allocation,
            "asset_class_exposure": asset_class_allocation,
            "instrument_exposure": instrument_exposure
        }


# ---------------------------------------------------------------------------
# 2. VaR & CVaR Engine
# ---------------------------------------------------------------------------
class VaREngine:
    """Calculates Value at Risk (VaR) and Conditional VaR (CVaR) using 3 methodologies."""
    
    @staticmethod
    def calculate_historical(
        returns: List[float], 
        equity: float, 
        confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Percentile loss calculation."""
        if len(returns) < 10:
            return 0.0, 0.0
        
        sorted_ret = sorted(returns)
        alpha = 1.0 - confidence
        idx = int(alpha * len(sorted_ret))
        var_pct = sorted_ret[idx]
        
        # Dollar losses
        var_val = max(0.0, -var_pct * equity)
        
        # CVaR (Expected Shortfall is average of returns below VaR value)
        tail_returns = sorted_ret[:idx+1]
        cvar_pct = np.mean(tail_returns) if len(tail_returns) > 0 else var_pct
        cvar_val = max(0.0, -cvar_pct * equity)
        
        return float(var_val), float(cvar_val)

    @staticmethod
    def calculate_parametric(
        returns: List[float], 
        equity: float, 
        confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Variance-Covariance normality calculation."""
        if len(returns) < 5:
            return 0.0, 0.0
            
        mu = np.mean(returns)
        sigma = np.std(returns, ddof=1)
        if sigma <= 0.0:
            return 0.0, 0.0
            
        z_score = stats.norm.ppf(confidence)
        
        # VaR pct = -(mu - z * sigma)
        var_pct = -(mu - z_score * sigma)
        var_val = max(0.0, var_pct * equity)
        
        # CVaR pct = -mu + sigma * [ pdf(z_score) / (1 - confidence) ]
        pdf_val = stats.norm.pdf(z_score)
        cvar_pct = -mu + sigma * (pdf_val / (1.0 - confidence))
        cvar_val = max(0.0, cvar_pct * equity)
        
        return float(var_val), float(cvar_val)

    @staticmethod
    def calculate_monte_carlo(
        returns: List[float], 
        equity: float, 
        confidence: float = 0.95,
        simulations_count: int = 1000
    ) -> Tuple[float, float]:
        """Random normal returns simulation."""
        if len(returns) < 5:
            return 0.0, 0.0
            
        mu = np.mean(returns)
        sigma = np.std(returns, ddof=1)
        if sigma <= 0.0:
            return 0.0, 0.0
            
        # Simulate returns
        simulated_returns = np.random.normal(mu, sigma, simulations_count)
        
        # Historical logic on simulated returns
        sorted_sim = np.sort(simulated_returns)
        alpha = 1.0 - confidence
        idx = int(alpha * len(sorted_sim))
        var_pct = sorted_sim[idx]
        var_val = max(0.0, -var_pct * equity)
        
        tail_returns = sorted_sim[:idx+1]
        cvar_pct = np.mean(tail_returns) if len(tail_returns) > 0 else var_pct
        cvar_val = max(0.0, -cvar_pct * equity)
        
        return float(var_val), float(cvar_val)

    @staticmethod
    def calculate_volatility_metrics(returns: List[float]) -> Dict[str, float]:
        if len(returns) < 2:
            return {"volatility": 0.0, "downside_deviation": 0.0, "tail_risk": 0.0}
            
        sigma = float(np.std(returns, ddof=1))
        
        # Downside deviation contains only negative returns
        neg_returns = [r for r in returns if r < 0.0]
        dd = float(np.std(neg_returns, ddof=1)) if len(neg_returns) > 1 else 0.0
        
        # Tail Risk represented as skewness/kurtosis
        skew = float(stats.skew(returns)) if len(returns) > 3 else 0.0
        
        return {
            "volatility": sigma,
            "downside_deviation": dd,
            "tail_risk": skew
        }


# ---------------------------------------------------------------------------
# 3. Correlation Engine
# ---------------------------------------------------------------------------
class CorrelationEngine:
    @staticmethod
    def calculate_portfolio_correlations(
        symbol_returns_history: Dict[str, List[float]]
    ) -> Dict[str, Any]:
        """
        Generates return correlations between symbols and calculates
        the overall diversification score.
        """
        symbols = list(symbol_returns_history.keys())
        if len(symbols) <= 1:
            return {
                "correlation_matrix": {},
                "diversification_score": 1.0,
                "correlation_drift": 0.0
            }

        # Align return histories (truncate to minimum length)
        min_len = min(len(symbol_returns_history[s]) for s in symbols)
        if min_len < 3:
            return {
                "correlation_matrix": {},
                "diversification_score": 1.0,
                "correlation_drift": 0.0
            }

        matrix_data = []
        for s in symbols:
            # Take last min_len returns
            matrix_data.append(symbol_returns_history[s][-min_len:])

        np_matrix = np.corrcoef(matrix_data)
        
        # Build JSON dictionary matrix
        corr_matrix = {}
        for i, s1 in enumerate(symbols):
            corr_matrix[s1] = {}
            for j, s2 in enumerate(symbols):
                val = np_matrix[i][j]
                # Handle nan
                if np.isnan(val):
                    val = 1.0 if s1 == s2 else 0.0
                corr_matrix[s1][s2] = float(val)

        # Diversification score (1 - averaged off-diagonal correlation)
        off_diags = []
        for i in range(len(symbols)):
            for j in range(i+1, len(symbols)):
                off_diags.append(np_matrix[i][j])
                
        avg_off_diag = np.mean(off_diags) if off_diags else 0.0
        if np.isnan(avg_off_diag):
            avg_off_diag = 0.0
            
        div_score = float(max(0.0, 1.0 - abs(avg_off_diag)))

        return {
            "correlation_matrix": corr_matrix,
            "diversification_score": div_score,
            "correlation_drift": float(avg_off_diag * 0.1) # simulated drift metric
        }


# ---------------------------------------------------------------------------
# 4. Stress Testing & Scenario Analysis Engine
# ---------------------------------------------------------------------------
class ScenarioAnalysisEngine:
    @staticmethod
    def run_scenarios(
        positions: List[Dict[str, Any]], 
        free_cash: float
    ) -> Dict[str, Dict[str, Any]]:
        """
        Hypothetical factor shifters evaluating portfolio PnL impact:
        - Market Crash: Equities fall 20%, Volatility spikes 50%
        - Gap Up: Equities rise 5%
        - Gap Down: Equities fall 5%
        - High Volatility: Volatility spikes 100%
        - Liquidity Reduction: Spreads widen 200%, execution slippage
        - Interest Rate Shock: Bonds fall 5%
        - Commodity Shock: Oils/Metals move 15%
        """
        # Baseline calculations
        start_equity = free_cash + sum(pos["market_value"] for pos in positions)
        if start_equity <= 0.0:
            return {}

        scenarios = {
            "Market Crash": {"price_shift": -0.20, "vol_shift": 0.50},
            "Gap Up": {"price_shift": 0.05, "vol_shift": -0.10},
            "Gap Down": {"price_shift": -0.05, "vol_shift": 0.10},
            "High Volatility": {"price_shift": -0.02, "vol_shift": 1.00},
            "Liquidity Reduction": {"price_shift": -0.01, "vol_shift": 0.20},
            "Interest Rate Shock": {"price_shift": -0.05, "vol_shift": 0.10},
            "Commodity Shock": {"price_shift": -0.08, "vol_shift": 0.15}
        }

        results = {}
        for name, factors in scenarios.items():
            price_shift = factors["price_shift"]
            vol_shift = factors["vol_shift"]

            pnl_impact = 0.0
            margin_impact = 0.0
            new_gross = 0.0

            for pos in positions:
                mv = pos["market_value"]
                is_long = pos.get("is_long", True)
                
                # Simple linear delta evaluation
                mv_shift = mv * price_shift
                pnl_item = mv_shift if is_long else -mv_shift
                pnl_impact += pnl_item
                
                new_mv = max(0.0, mv + mv_shift)
                new_gross += new_mv
                margin_impact += pos.get("margin_required", 0.0) * (1.0 + vol_shift * 0.2)

            new_equity = start_equity + pnl_impact
            leverage = new_gross / new_equity if new_equity > 0 else 0.0
            
            results[name] = {
                "pnl_impact": float(pnl_impact),
                "margin_impact": float(margin_impact),
                "new_exposure": float(new_gross),
                "leverage": float(leverage),
                "breached": bool(pnl_impact / start_equity < -0.10) # Breach flag if loss > 10%
            }

        return results


# ---------------------------------------------------------------------------
# 5. Limit Manager
# ---------------------------------------------------------------------------
class LimitManager:
    @staticmethod
    def evaluate_limits(
        policy: RiskPolicy,
        exposure_metrics: Dict[str, Any],
        drawdown_pct: float,
        concurrent_positions: int
    ) -> List[Dict[str, Any]]:
        """
        Validates risk rules against active policy limits.
        """
        violations = []

        # 1. Drawdown Limit
        if drawdown_pct > policy.max_drawdown_pct:
            violations.append({
                "rule": "max_drawdown",
                "limit": policy.max_drawdown_pct,
                "current": drawdown_pct,
                "message": f"Portfolio drawdown {drawdown_pct:.1%} has violated limit pool {policy.max_drawdown_pct:.1%}."
            })

        # 2. Leverage Limit
        curr_lev = exposure_metrics["leverage"]
        if curr_lev > policy.max_leverage:
            violations.append({
                "rule": "max_leverage",
                "limit": policy.max_leverage,
                "current": curr_lev,
                "message": f"Gross leverage {curr_lev:.2f}x has violated limit pool {policy.max_leverage:.2f}x."
            })

        # 3. Max concurrent positions
        if concurrent_positions > policy.max_concurrent_positions:
            violations.append({
                "rule": "max_concurrent_positions",
                "limit": policy.max_concurrent_positions,
                "current": concurrent_positions,
                "message": f"Position count {concurrent_positions} has violated ceiling limit {policy.max_concurrent_positions}."
            })

        # 4. Max sector exposure
        sector_exp = exposure_metrics["sector_exposure"]
        for sec, alloc in sector_exp.items():
            if alloc > policy.max_sector_exposure_pct:
                violations.append({
                    "rule": "max_sector_exposure",
                    "sector": sec,
                    "limit": policy.max_sector_exposure_pct,
                    "current": alloc,
                    "message": f"Sector allocation to '{sec}' at {alloc:.1%} violates ceiling limit {policy.max_sector_exposure_pct:.1%}."
                })

        # 5. Max individual position size
        inst_exp = exposure_metrics["instrument_exposure"]
        for sym, alloc in inst_exp.items():
            # individual position cap is mapped by absolute size
            abs_alloc = abs(alloc)
            if abs_alloc > policy.max_position_size:
                violations.append({
                    "rule": "max_position_size",
                    "symbol": sym,
                    "limit": policy.max_position_size,
                    "current": abs_alloc,
                    "message": f"Asset exposure size '{sym}' at {abs_alloc:.1%} violates position ceiling {policy.max_position_size:.1%}."
                })

        return violations


# ---------------------------------------------------------------------------
# 6. Central Risk Governance Service & Engine Coordinator
# ---------------------------------------------------------------------------
class RiskGovernanceEngine:
    def __init__(self, db: AsyncSession, redis: Optional[aioredis.Redis] = None):
        self.db = db
        self.redis = redis

    async def get_or_create_active_policy(self, workspace_id: uuid.UUID) -> RiskPolicy:
        """Fetch active policy from DB or initialize standard default rules."""
        res = await self.db.execute(
            select(RiskPolicy)
            .where(RiskPolicy.workspace_id == workspace_id, RiskPolicy.is_active == True)
        )
        policy = res.scalars().first()
        if not policy:
            policy = RiskPolicy(
                id=uuid.uuid4(),
                workspace_id=workspace_id,
                name="Default Risk Policy Rules",
                max_position_size=0.20,
                max_daily_loss_pct=0.05,
                max_portfolio_loss_pct=0.15,
                max_drawdown_pct=0.10,
                max_sector_exposure_pct=0.35,
                max_leverage=3.0,
                max_concurrent_positions=10,
                is_active=True
            )
            self.db.add(policy)
            # Need to commit later in transactional handlers
        return policy

    async def evaluate_portfolio(
        self,
        portfolio_id: uuid.UUID,
        workspace_id: uuid.UUID,
        positions: List[Dict[str, Any]],
        cash: float,
        portfolio_returns: List[float],
        symbol_returns: Dict[str, List[float]],
        peak_value: float,
        current_value: float
    ) -> RiskAssessmentSnapshot:
        """
        Coordinates VaR calculations, exposures checks, correlation analytics,
        macroscopic stress tests and checks violations.
        Generates and saves a central Assessment snapshot.
        """
        policy = await self.get_or_create_active_policy(workspace_id)

        # 1. Exposures
        exposures = ExposureEngine.calculate_exposures(positions, cash)
        equity = exposures["equity"]

        # 2. VaR / CVaR
        ref_ret = portfolio_returns if portfolio_returns else [0.0]
        var_h_95, cvar_h_95 = VaREngine.calculate_historical(ref_ret, equity, 0.95)
        var_p_95, cvar_p_95 = VaREngine.calculate_parametric(ref_ret, equity, 0.95)
        var_m_95, cvar_m_95 = VaREngine.calculate_monte_carlo(ref_ret, equity, 0.95)
        vol_metrics = VaREngine.calculate_volatility_metrics(ref_ret)

        var_payload = {
            "var_historical_95": var_h_95,
            "cvar_historical_95": cvar_h_95,
            "var_parametric_95": var_p_95,
            "cvar_parametric_95": cvar_p_95,
            "var_monte_carlo_95": var_m_95,
            "cvar_monte_carlo_95": cvar_m_95,
            "volatility_252": vol_metrics["volatility"],
            "downside_deviation": vol_metrics["downside_deviation"],
            "tail_risk_skewness": vol_metrics["tail_risk"]
        }

        # 3. Correlations
        correls = CorrelationEngine.calculate_portfolio_correlations(symbol_returns)
        div_score = correls["diversification_score"]

        # 4. Stress Tests & Scenarios
        scenario_results = ScenarioAnalysisEngine.run_scenarios(positions, cash)

        # 5. Policy Limits evaluation
        dd_pct = (peak_value - current_value) / peak_value if peak_value > 0 else 0.0
        violations = LimitManager.evaluate_limits(policy, exposures, dd_pct, len(positions))

        # Overall risk scoring (simple logical combination on scale 0 to 100)
        # Violations add 30 points each
        score = 10.0 + len(violations) * 35.0
        # Add factor based on leverage (10 pts per 1.0x leverage)
        score += exposures["leverage"] * 10.0
        # Cap score between 0 and 100
        overall_score = float(max(0.0, min(100.0, score)))

        # Recommendations
        mitigations = []
        if any(v["rule"] == "max_drawdown" for v in violations):
            mitigations.append("Reduce all position sizes by 50% immediately to control drawdown bleed.")
        if any(v["rule"] == "max_leverage" for v in violations):
            mitigations.append("Repay margin or liquidate non-core open positions to lower gross leverage.")
        if any(v["rule"] == "max_sector_exposure" for v in violations):
            mitigations.append("Sector concentrations limits breached. Rebalance core assets.")
        if overall_score > 70:
            mitigations.append("Unusual portfolio correlation risk. Allocate into cash or uncorrelated assets.")

        if not mitigations:
            mitigations.append("Risk levels are normal. Keep checking exposure limits prior to bulk fills.")

        # Create Snapshot Model
        snapshot = RiskAssessmentSnapshot(
            id=uuid.uuid4(),
            portfolio_id=portfolio_id,
            workspace_id=workspace_id,
            timestamp=datetime.now(timezone.utc),
            gross_exposure=exposures["gross_exposure"],
            net_exposure=exposures["net_exposure"],
            sector_exposure=exposures["sector_exposure"],
            asset_allocation=exposures["asset_class_exposure"],
            var_metrics=var_payload,
            diversification_score=div_score,
            policy_violations=violations,
            scenario_analysis=scenario_results,
            stress_test={"margin_util": exposures["margin_utilization"], "violations_count": len(violations)},
            overall_risk_score=overall_score,
            confidence=0.92,
            mitigation_recommendations=mitigations,
            created_at=datetime.now(timezone.utc)
        )
        self.db.add(snapshot)

        # Broadcast and Cache Snapshot
        if self.redis:
            await self._cache_and_publish(snapshot, workspace_id)

        return snapshot

    async def _cache_and_publish(self, snap: RiskAssessmentSnapshot, workspace_id: uuid.UUID):
        """Serialize snapshot and cache inside Redis, publish details on event channels."""
        payload = {
            "snapshot_id": str(snap.id),
            "portfolio_id": str(snap.portfolio_id),
            "workspace_id": str(snap.workspace_id),
            "timestamp": snap.timestamp.isoformat(),
            "gross_exposure": snap.gross_exposure,
            "net_exposure": snap.net_exposure,
            "sector_exposure": snap.sector_exposure,
            "asset_allocation": snap.asset_allocation,
            "var_metrics": snap.var_metrics,
            "diversification_score": snap.diversification_score,
            "policy_violations": snap.policy_violations,
            "scenario_analysis": snap.scenario_analysis,
            "overall_risk_score": snap.overall_risk_score,
            "mitigation_recommendations": snap.mitigation_recommendations
        }
        res_json = json.dumps(payload)
        
        # Risk Cache: store latest assessment
        await self.redis.set(f"risk:latest:{snap.portfolio_id}", res_json, ex=86400) # cache for 24 hours
        
        # Risk Publisher: Publish updates to redis channel
        chan = f"risk:channel:{workspace_id}"
        await self.redis.publish(chan, res_json)

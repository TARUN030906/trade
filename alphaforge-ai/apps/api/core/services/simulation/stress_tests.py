import time
import uuid
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.digital_twin import DigitalTwin, Scenario, SimulationSnapshot

class StressTestingEngine:
    """Simulates market shock constraints (Black Swan crashes, interest rate spikes)."""

    @staticmethod
    async def run_stress_test(
        db: AsyncSession,
        twin: DigitalTwin,
        scenario: Scenario,
        shock_type: str = "CRASH_SCENARIOS"
    ) -> SimulationSnapshot:
        start_time = time.time()
        
        state = twin.state_data
        vars_payload = scenario.variables
        
        # Core holdings
        holdings = state.get("holdings", {"AAPL": 1000, "MSFT": 800})
        cash = float(state.get("cash_usd", 250000.0))
        
        prev_portfolio_val = float(sum(holdings.values()) * 150.0 + cash)
        
        # Shock factors configuration
        shocks = {
            "CRASH_SCENARIOS": {"equity_impact": -0.35, "cash_impact": 0.0, "description": "Global equity collapse (similar to 2008)"},
            "HIGH_VOLATILITY": {"equity_impact": -0.05, "cash_impact": 0.0, "description": "VIX spikes above 50 index level"},
            "BLACK_SWAN_EVENTS": {"equity_impact": -0.50, "cash_impact": -0.1, "description": "Unexpected systemic breakdown"},
            "LIQUIDITY_CRISIS": {"equity_impact": -0.15, "cash_impact": -0.3, "description": "Severe discount rate spreads expansion"},
            "SECTOR_ROTATION": {"equity_impact": -0.10, "cash_impact": 0.0, "description": "Capital shifts from tech to financials"},
            "MACROECONOMIC_EVENTS": {"equity_impact": -0.20, "cash_impact": -0.05, "description": "Hyperinflation and central rate hikes"}
        }

        selected_shock = shocks.get(shock_type.upper(), shocks["CRASH_SCENARIOS"])
        eq_impact = selected_shock["equity_impact"]
        cs_impact = selected_shock["cash_impact"]

        # Run stress calculation
        new_equity_val = float(sum(holdings.values()) * 150.0) * (1.0 + eq_impact)
        new_cash_val = cash * (1.0 + cs_impact)
        stressed_portfolio_val = new_equity_val + new_cash_val
        
        pct_loss = (stressed_portfolio_val - prev_portfolio_val) / prev_portfolio_val

        execution_duration_ms = (time.time() - start_time) * 1000.0

        snapshot = SimulationSnapshot(
            simulation_id=str(uuid.uuid4()),
            twin_id=str(twin.id),
            scenario_id=str(scenario.id),
            simulation_type="STRESS_TEST",
            market_state_version=twin.version,
            portfolio_state_version=twin.version,
            assumptions={"shock_rules": selected_shock},
            input_parameters={**vars_payload, "shock_type": shock_type},
            random_seed=777,
            optimization_objectives={"objective": "stress_resilience"},
            risk_metrics={
                "base_portfolio_valuation": round(prev_portfolio_val, 2),
                "stressed_portfolio_valuation": round(stressed_portfolio_val, 2),
                "absolute_loss_amount": round(prev_portfolio_val - stressed_portfolio_val, 2),
                "percent_drawdown": round(pct_loss * 100.0, 2)
            },
            forecast_results={
                "outcome": "STRESSED_DECAY",
                "affected_sectors": ["TECHNOLOGY" if shock_type == "SECTOR_ROTATION" else "ALL"]
            },
            decision_recommendations={
                "recommendation": f"Increase portfolio liquidity reserves by at least {abs(pct_loss) * 10: .1f}% to absorb this {shock_type} shock."
            },
            confidence_score=0.75,
            execution_duration_ms=execution_duration_ms
        )

        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

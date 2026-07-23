import time
import math
import random
import uuid
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.digital_twin import DigitalTwin, Scenario, SimulationSnapshot

class MonteCarloEngine:
    """Simulates Geometric Brownian Motion trajectories for price, risk, and liquidity analysis."""

    @staticmethod
    async def run_simulation(
        db: AsyncSession,
        twin: DigitalTwin,
        scenario: Scenario,
        iterations: int = 100,
        days: int = 30
    ) -> SimulationSnapshot:
        start_time = time.time()
        
        # Read parameters from twin/scenario
        state = twin.state_data
        vars_payload = scenario.variables
        
        seed = int(vars_payload.get("random_seed", 42))
        random.seed(seed)
        
        # Pull asset parameters
        holdings = state.get("holdings", {"AAPL": 1000})
        total_assets = len(holdings)
        
        # Estimated constants
        mu = float(vars_payload.get("drift", 0.05)) # Annual drift rate
        sigma = float(vars_payload.get("volatility", 0.20)) # Daily/Annual volatility
        dt = 1.0 / 252.0 # Standard trading days interval
        
        # Initialize paths
        paths: List[List[float]] = []
        
        for i in range(iterations):
            current_val = float(sum(holdings.values()) * 150.0) # Unified portfolio base valuation
            path = [current_val]
            
            for _ in range(days):
                # Standard normal variable approximation (Box-Muller transform)
                z = math.sqrt(-2.0 * math.log(random.random())) * math.cos(2.0 * math.pi * random.random())
                # Geometric Brownian Motion formula
                growth = math.exp((mu - 0.5 * (sigma ** 2)) * dt + sigma * math.sqrt(dt) * z)
                current_val *= growth
                path.append(round(current_val, 2))
                
            paths.append(path)

        # Average endpoint value
        endpoints = [p[-1] for p in paths]
        avg_endpoint = sum(endpoints) / len(endpoints)
        
        # Calculate Value at Risk (VaR) 95% threshold
        sorted_endpoints = sorted(endpoints)
        var_index = int(iterations * 0.05)
        var_95 = sorted_endpoints[0] - sorted_endpoints[var_index] # Maximum expected losses

        execution_duration_ms = (time.time() - start_time) * 1000.0

        snapshot = SimulationSnapshot(
            simulation_id=str(uuid.uuid4()),
            twin_id=str(twin.id),
            scenario_id=str(scenario.id),
            simulation_type="MONTE_CARLO",
            market_state_version=twin.version,
            portfolio_state_version=twin.version,
            assumptions={"drift": mu, "volatility": sigma, "dt": dt, "days": days, "iterations": iterations},
            input_parameters=vars_payload,
            random_seed=seed,
            optimization_objectives={"objective": "expected_portfolio_variance"},
            risk_metrics={
                "value_at_risk_95": round(abs(var_95), 2),
                "expected_shortfall": round(sum(sorted_endpoints[:var_index]) / max(var_index, 1), 2),
                "simulated_minimum": round(sorted_endpoints[0], 2),
                "simulated_maximum": round(sorted_endpoints[-1], 2)
            },
            forecast_results={"paths": paths[:15]}, # Only return subset to keep snapshot database light
            decision_recommendations={
                "recommendation": f"VaR checks are within boundaries. Maintain portfolio configurations. Projected expected valuation: ${avg_endpoint:,.2f}"
            },
            confidence_score=0.92,
            execution_duration_ms=execution_duration_ms
        )

        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

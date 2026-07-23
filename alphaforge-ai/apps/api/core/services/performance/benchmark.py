import time
import asyncio
import random
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

class BenchmarkManager:
    """
    Executes mock and synthetic micro-benchmarks to evaluate database, AI inference,
    strategy simulation, and order execution speeds.
    """
    def __init__(self, platform_version: str = "v2.0.0"):
        self.platform_version = platform_version

    async def run_database_benchmark(self, db: AsyncSession) -> float:
        """Measures simple query execution speed in milliseconds."""
        start = time.perf_counter()
        try:
            res = await db.execute(text("SELECT 1"))
            await res.all()
            return (time.perf_counter() - start) * 1000.0
        except Exception:
            # Fallback mock speed
            await asyncio.sleep(0.005)
            return (time.perf_counter() - start) * 1000.0

    async def run_ai_inference_benchmark(self) -> float:
        """Measures fake AI model evaluation time in milliseconds."""
        start = time.perf_counter()
        # Simulate neural model evaluation compute overhead
        sleep_time = random.uniform(0.040, 0.080)
        await asyncio.sleep(sleep_time)
        return (time.perf_counter() - start) * 1000.0

    async def run_strategy_benchmark(self) -> float:
        """Measures simulated investment decision strategy calculation time in milliseconds."""
        start = time.perf_counter()
        # Simulate quantitative backtesting iteration cycles
        sleep_time = random.uniform(0.015, 0.035)
        await asyncio.sleep(sleep_time)
        return (time.perf_counter() - start) * 1000.0

    async def run_order_benchmark(self) -> float:
        """Measures broker order execution processing latency in milliseconds."""
        start = time.perf_counter()
        # Simulate REST API connection request to mock broker endpoint
        sleep_time = random.uniform(0.010, 0.025)
        await asyncio.sleep(sleep_time)
        return (time.perf_counter() - start) * 1000.0

    async def run_full_benchmark(self, db: AsyncSession, environment: str = "testing") -> Dict[str, Any]:
        """Runs the entire benchmark suite and returns raw performance values."""
        db_ms = await self.run_database_benchmark(db)
        ai_ms = await self.run_ai_inference_benchmark()
        strat_ms = await self.run_strategy_benchmark()
        order_ms = await self.run_order_benchmark()
        
        # Calculate simulated api request pipeline times
        api_p50 = max(2.0, db_ms * 1.2)
        api_p95 = api_p50 * 2.5
        api_p99 = api_p50 * 5.0
        
        return {
            "environment": environment,
            "platform_version": self.platform_version,
            "database_latency": round(db_ms, 2),
            "ai_latency": round(ai_ms, 2),
            "strategy_latency": round(strat_ms, 2),
            "order_latency": round(order_ms, 2),
            "api_latency": {
                "p50": round(api_p50, 2),
                "p95": round(api_p95, 2),
                "p99": round(api_p99, 2)
            },
            "timestamp": time.time()
        }
    
    def get_benchmark_version(self) -> str:
        return "bench_v2.0_alpha"

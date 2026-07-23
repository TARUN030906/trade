import asyncio
import time
from typing import Dict, Any, List, Callable, Awaitable

class LoadTestingManager:
    """
    Orchestrates simulated API traffic profiles ( nominal load, spike, stress, soak)
    to measure system performance degradation.
    """
    def __init__(self):
        pass

    async def execute_traffic_profile(
        self, 
        task_func: Callable[[], Awaitable[bool]], 
        profile_type: str = "LOAD", 
        target_concurrency: int = 10, 
        duration_seconds: float = 2.0
    ) -> Dict[str, Any]:
        """
        Runs synthetic traffic simulation profiles.
        Supported profiles:
        - LOAD: Nominal, sustained concurrent requests.
        - STRESS: Linearly scaling concurrency from 1 to target_concurrency.
        - SPIKE: Instant load scaling to target_concurrency and drops.
        - SOAK: Extended sustained concurrency load.
        """
        results: List[bool] = []
        errors = 0
        latencies = []
        
        start_time = time.perf_counter()
        end_time = start_time + duration_seconds
        
        # Concurrency execution orchestrations
        async def run_single_request():
            nonlocal errors
            r_start = time.perf_counter()
            try:
                success = await task_func()
                latencies.append((time.perf_counter() - r_start) * 1000.0)
                results.append(success)
            except Exception:
                errors += 1
                results.append(False)

        # Build traffic profile workloads scheduling
        active_tasks = []
        retry_interval = 0.05
        
        while time.perf_counter() < end_time:
            # Determine current load scaling factors
            elapsed = time.perf_counter() - start_time
            if profile_type == "STRESS":
                # Scale concurrency linearly over time
                current_limit = max(1, int(target_concurrency * (elapsed / duration_seconds)))
            elif profile_type == "SPIKE":
                # Run target concurrency instantly in a single batch
                current_limit = target_concurrency if elapsed < (duration_seconds * 0.3) else 2
            else: # LOAD or SOAK
                # Constant concurrency
                current_limit = target_concurrency

            # Filter done tasks
            active_tasks = [t for t in active_tasks if not t.done()]
            
            # Spawn new requests if limit allows
            to_spawn = current_limit - len(active_tasks)
            for _ in range(to_spawn):
                active_tasks.append(asyncio.create_task(run_single_request()))
                
            await asyncio.sleep(retry_interval)

        # Wait remaining tasks
        if active_tasks:
            await asyncio.gather(*active_tasks, return_exceptions=True)

        total_runs = len(results)
        successes = sum(1 for r in results if r is True)
        failed = total_runs - successes + errors
        
        total_duration = time.perf_counter() - start_time
        throughput_rps = total_runs / total_duration if total_duration > 0 else 0.0
        
        p50 = 0.0
        p95 = 0.0
        if latencies:
            latencies.sort()
            p50 = latencies[int(len(latencies) * 0.50)]
            p95 = latencies[int(len(latencies) * 0.95)]

        return {
            "profile_type": profile_type,
            "target_concurrency": target_concurrency,
            "duration_seconds": round(total_duration, 2),
            "total_requests_executed": total_runs,
            "successful_requests": successes,
            "failed_requests": failed,
            "throughput_rps": round(throughput_rps, 1),
            "latency_ms_p50": round(p50, 1),
            "latency_ms_p95": round(p95, 1)
        }

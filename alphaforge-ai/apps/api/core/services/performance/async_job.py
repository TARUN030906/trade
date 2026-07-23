import asyncio
import time
from typing import Dict, Any, List, Callable, Awaitable

class AsyncJobOptimizer:
    """
    Optimizes AsyncIO task scheduler processing: queue tracking, dynamic worker numbers,
    parallel batch dispatching, and retry loops backoffs.
    """
    def __init__(self):
        self.queue_sizes: Dict[str, int] = {}
        self.retry_counts: Dict[str, int] = {}
        self.worker_allocations: Dict[str, int] = {}

    def report_queue_backlog(self, queue_name: str, current_size: int):
        """Logs queue size metrics."""
        self.queue_sizes[queue_name] = current_size

    def determine_optimal_workers(self, queue_name: str) -> int:
        """
        Dynamically calculates recommended worker thread counts based on
        queue growth and lock contention.
        """
        backlog = self.queue_sizes.get(queue_name, 0)
        # Scales workers up to a peak cap (e.g. 1 worker per 20 entries, default min 2, max 16)
        recommended = max(2, min(16, backlog // 20))
        self.worker_allocations[queue_name] = recommended
        return recommended

    async def execute_parallel_batch(self, tasks: List[Callable[[], Awaitable[Any]]], concurrency_limit: int = 10) -> List[Any]:
        """
        Batches and maps AsyncIO operations in parallel threads using Semaphore limits
        to prevent event loop exhaustion.
        """
        sem = asyncio.Semaphore(concurrency_limit)
        results = []

        async def worker(task_func):
            async with sem:
                return await task_func()

        # Gather batch metrics
        start = time.perf_counter()
        futures = [worker(t) for t in tasks]
        results = await asyncio.gather(*futures, return_exceptions=True)
        return results

    def track_job_retry(self, job_type: str) -> float:
        """
        Tracks retry rates to implement jittered exponential backoffs
        and prevent self-induced DDoS storms.
        """
        count = self.retry_counts.get(job_type, 0) + 1
        self.retry_counts[job_type] = count
        
        # Exponential delay calculation with random jitter
        import random
        delay = min(60.0, 1.0 * (1.5 ** count))
        jitter = delay * 0.15
        return delay + random.uniform(-jitter, jitter)

    def reset_retry(self, job_type: str):
        """Clears job execution failure counts."""
        self.retry_counts.pop(job_type, None)

    def get_optimizer_telemetry(self) -> Dict[str, Any]:
        """Returns scheduler queues and worker concurrency lists."""
        return {
            "queues_backlogs": self.queue_sizes,
            "allocated_concurrency": self.worker_allocations,
            "unresolved_retries": self.retry_counts
        }

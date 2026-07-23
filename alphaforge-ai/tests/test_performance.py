import pytest
import os
import sys
import uuid
import time
from datetime import datetime

# Setup environment variables
os.environ["TESTING"] = "true"

# Ensure apps/api directory is in PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai", "apps", "api"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alphaforge-ai"))

# Import performance optimizer modules
from core.services.performance.profiler import PerformanceProfiler
from core.services.performance.database import DatabaseOptimizer
from core.services.performance.cache import CacheOptimizationEngine
from core.services.performance.api import APIPerformanceManager
from core.services.performance.websocket import WebSocketOptimizationEngine
from core.services.performance.async_job import AsyncJobOptimizer
from core.services.performance.system import SystemResourceOptimizer, ObjectPool
from core.services.performance.benchmark import BenchmarkManager
from core.services.performance.load import LoadTestingManager
from core.services.performance.capacity import CapacityPlanningEngine
from core.services.performance.manager import OptimizationManager
from core.models.performance_snapshot import PerformanceSnapshot
from sqlalchemy import select

# Define Mock Database Session for Isolated Testing
class MockDBResult:
    def __init__(self, data=None):
        self._data = data or []
    def scalars(self):
        return self
    def scalar_one_or_none(self):
        return self._data[0] if self._data else None
    def first(self):
        return self._data[0] if self._data else None
    def all(self):
        return self._data
    def __await__(self):
        return self._async_all().__await__()
    async def _async_all(self):
        return self._data

class MockAsyncSession:
    def __init__(self):
        self.added = []
    def add(self, obj):
        if hasattr(obj, 'id') and obj.id is None:
            obj.id = str(uuid.uuid4())
        self.added.append(obj)
    async def commit(self):
        pass
    async def refresh(self, obj):
        pass
    async def execute(self, query, *args, **kwargs):
        from sqlalchemy.sql.selectable import Select
        if isinstance(query, Select):
            return MockDBResult(self.added)
        return MockDBResult([1])
    async def close(self):
        pass

def test_profiler_dump():
    """Verifies profiler successfully extracts py thread frames and timings."""
    profiler = PerformanceProfiler()
    
    profiler.start_section("test_run")
    time.sleep(0.002)
    duration = profiler.end_section("test_run")
    assert duration > 0.0
    
    status = profiler.get_profiler_status()
    assert "active_threads_count" in status
    
    threads = profiler.capture_thread_dump()
    assert len(threads) > 0
    assert "thread_id" in threads[0]

@pytest.mark.asyncio
async def test_db_optimizer_explain_and_recs():
    """Asserts DatabaseOptimizer explanation plans and indexes recommendation outputs."""
    db_opt = DatabaseOptimizer()
    db = MockAsyncSession()
    
    # Explain test
    plan = await db_opt.explain_query(db, "SELECT * FROM orders")
    assert len(plan) > 0
    
    # Recommendations index scan
    recs = await db_opt.get_index_recommendations(db)
    assert len(recs) > 0
    assert "recommended_ddl" in recs[0]
    
    # Connection metrics assertion
    pool = db_opt.get_connection_pool_metrics()
    assert pool["pool_size"] > 0

@pytest.mark.asyncio
async def test_multi_level_cache():
    """Asserts CacheOptimizationEngine L1/L2 hits, misses, TTL and warming loops."""
    # Setup without redis client (emulates L1 only)
    cache = CacheOptimizationEngine(redis_client=None)
    
    # Get absent key
    val = await cache.get("missing_key_token")
    assert val is None
    assert cache.get_stats()["misses"] == 1
    
    # Set & Get
    await cache.set("hot_coin", "BTCUSDT", ttl=10.0)
    val = await cache.get("hot_coin")
    assert val == "BTCUSDT"
    
    # Mass warming hydration
    warmup_items = {"ADA": "0.50", "ETH": "3400.0"}
    await cache.warm_cache(warmup_items)
    
    eth_val = await cache.get("ETH")
    assert eth_val == "3400.0"
    
    # Invalidation check
    await cache.invalidate("ETH")
    assert await cache.get("ETH") is None

def test_api_performance_serialization():
    """Checks APIPerformanceManager payload size calculation and compression ratios."""
    api = APIPerformanceManager()
    
    test_dict = {"status": "OK", "orders": [{"id": 1, "price": 100.5, "symbol": "AAPL"}] * 10}
    overhead = api.calculate_serialization_overhead(test_dict)
    
    assert "json" in overhead
    assert "binary_msgpack_analog" in overhead
    assert overhead["json"]["size_bytes"] > 0
    
    api.record_compression(1000, 400)
    assert api.get_compression_ratio() == 0.40

def test_websocket_compression_and_diffs():
    """Verifies WebSocketOptimizationEngine deflate and diff updates calculations."""
    ws = WebSocketOptimizationEngine()
    
    ws.register_connection("conn_user_1")
    assert "conn_user_1" in ws.active_connections
    
    # Delta update calculation
    prev = {"symbol": "AAPL", "price": 150.0, "volume": 1200}
    curr = {"symbol": "AAPL", "price": 150.5, "volume": 1200}
    
    diff = ws.compute_incremental_update(prev, curr)
    assert diff == {"price": 150.5} # only changed properties included
    
    # Deflate compressed stream size ratio
    payload = "AAPL-PRICE-UPDATE-TICKER-150.5-VOL-1200-STAMP-NOW" * 5
    compressed_bytes = ws.compress_payload(payload)
    assert len(compressed_bytes) < len(payload.encode('utf-8'))
    assert ws.get_compression_ratio() < 1.0

def test_async_job_allocations():
    """Checks AsyncJobOptimizer workers density mapping and jittered delays."""
    job_opt = AsyncJobOptimizer()
    
    # Scale concurrency on backlog logs
    job_opt.report_queue_backlog("trades_process", 100)
    optimal_workers = job_opt.determine_optimal_workers("trades_process")
    assert optimal_workers == 5 # 100 backlog / 20 = 5 workers
    
    # Backoff retry delay
    backoff = job_opt.track_job_retry("oms_sync")
    assert backoff > 0.0

def test_system_gc_object_pool():
    """Checks SystemResourceOptimizer collections and ObjectPool item recycling."""
    # Dynamic object pool reuse
    creator = lambda: list()
    pool = ObjectPool[list](creator, max_size=2)
    
    o1 = pool.acquire()
    assert isinstance(o1, list)
    
    o1.append("test")
    pool.release(o1)
    
    o2 = pool.acquire()
    assert len(o2) == 0 # Cleared state on release
    
    # Manual GC invoke
    sys_opt = SystemResourceOptimizer()
    gc_diag = sys_opt.run_garbage_collection()
    assert "unreachable_objects_freed" in gc_diag

def test_capacity_saturation_forecaster():
    """Verifies capacity warning boundaries and resource saturation scoring."""
    cap = CapacityPlanningEngine()
    
    # NOMINAL state check
    nominal = cap.evaluate_saturation_index(cpu_pct=15.0, memory_pct=50.0, active_websockets=10)
    assert nominal["status"] == "NOMINAL"
    
    # CRITICAL state check
    critical = cap.evaluate_saturation_index(cpu_pct=95.0, memory_pct=90.0, active_websockets=800)
    assert critical["status"] == "CRITICAL"
    
    # Scaling recommendations check
    rec = cap.suggest_optimal_scaling(current_replicas=3, saturation_score_pct=92.0)
    assert rec["action"] == "SCALE_OUT_FAST"
    assert rec["recommended_replicas"] == 5

@pytest.mark.asyncio
async def test_full_optimization_manager_tune():
    """Validates the OptimizationManager tune sequence pipeline execution."""
    manager = OptimizationManager()
    db = MockAsyncSession()
    
    tune_result = await manager.execute_system_tune(db, environment="testing")
    assert tune_result["status"] == "SUCCESS"
    assert "snapshot_id" in tune_result
    assert "tuning_summary" in tune_result
    
    snapshots = await manager.list_snapshots(db, limit=5)
    assert len(snapshots) > 0
    assert snapshots[0]["environment"] == "testing"
    assert snapshots[0]["database_latency"] > 0

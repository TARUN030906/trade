import time
from typing import Dict, Any, List

class APIPerformanceManager:
    """
    Manages API response latency, gzip/brotli compression codec efficiency,
    JSON/MessagePack/Binary serialization speed, and rate-limiting bucket utilization.
    """
    def __init__(self):
        self.route_metrics: Dict[str, List[float]] = {}
        self.compression_stats = {"before_bytes": 0, "after_bytes": 0}

    def record_request_latency(self, route: str, duration_ms: float):
        """Records a path latency measurement."""
        if route not in self.route_metrics:
            self.route_metrics[route] = []
        self.route_metrics[route].append(duration_ms)
        # Keep only the last 100 entries to prevent memory leak
        if len(self.route_metrics[route]) > 100:
            self.route_metrics[route].pop(0)

    def record_compression(self, original_size: int, compressed_size: int):
        """Records compression efficiency."""
        self.compression_stats["before_bytes"] += original_size
        self.compression_stats["after_bytes"] += compressed_size

    def calculate_serialization_overhead(self, raw_object: Any) -> Dict[str, Any]:
        """
        Synthesizes serialization benchmarks comparing JSON strings,
        MessagePack, and binary schemas.
        """
        import json
        import pickle
        
        # Benchmarking JSON overhead
        start_json = time.perf_counter()
        json_str = json.dumps(raw_object)
        json_time = (time.perf_counter() - start_json) * 1000.0
        json_len = len(json_str.encode('utf-8'))

        # Benchmarking pickle (represents close analog to binary protocols, e.g. protobuf/msgpack)
        start_bin = time.perf_counter()
        bin_bytes = pickle.dumps(raw_object)
        bin_time = (time.perf_counter() - start_bin) * 1000.0
        bin_len = len(bin_bytes)

        return {
            "json": {
                "size_bytes": json_len,
                "serialize_time_ms": json_time
            },
            "binary_msgpack_analog": {
                "size_bytes": bin_len,
                "serialize_time_ms": bin_time,
                "size_reduction_pct": round((1 - bin_len / max(json_len, 1)) * 100, 1),
                "speedup_ratio": round(json_time / max(bin_time, 0.0001), 1)
            }
        }

    def get_avg_route_latencies(self) -> Dict[str, float]:
        """Calculates average latencies per route."""
        averages = {}
        for route, history in self.route_metrics.items():
            if history:
                averages[route] = sum(history) / len(history)
        return averages

    def get_compression_ratio(self) -> float:
        """Returns the accumulated network payload size reduction ratio."""
        before = self.compression_stats["before_bytes"]
        after = self.compression_stats["after_bytes"]
        if before == 0:
            return 1.0
        return after / before

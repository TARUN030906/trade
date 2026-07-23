import time
import zlib
import json
from typing import Dict, Any, Set, Optional

class WebSocketOptimizationEngine:
    """
    Optimizes WebSocket streaming: connection pools, heartbeat validation,
    incremental updates (decisions deltas), data compression, and client backoff.
    """
    def __init__(self):
        self.active_connections: Set[str] = set()
        self.connection_last_ping: Dict[str, float] = {}
        self.bytes_sent_compressed = 0
        self.bytes_sent_raw = 0

    def register_connection(self, connection_id: str):
        """Registers a newly routed WebSocket connection block."""
        self.active_connections.add(connection_id)
        self.connection_last_ping[connection_id] = time.time()

    def remove_connection(self, connection_id: str):
        """Stops tracking active socket state."""
        self.active_connections.discard(connection_id)
        self.connection_last_ping.pop(connection_id, None)

    def record_ping(self, connection_id: str):
        """Updates last received heartbeat timestamp."""
        if connection_id in self.active_connections:
            self.connection_last_ping[connection_id] = time.time()

    def get_stale_connections(self, timeout_seconds: float = 30.0) -> Set[str]:
        """Identifies websocket frames that missed heartbeats."""
        now = time.time()
        stale = set()
        for conn_id, last_ping in self.connection_last_ping.items():
            if now - last_ping > timeout_seconds:
                stale.add(conn_id)
        return stale

    def compress_payload(self, text_payload: str) -> bytes:
        """Compresses frames using zlib deflate for network efficiency."""
        raw_bytes = text_payload.encode('utf-8')
        compressed = zlib.compress(raw_bytes, level=6)
        
        self.bytes_sent_raw += len(raw_bytes)
        self.bytes_sent_compressed += len(compressed)
        return compressed

    def get_compression_ratio(self) -> float:
        """Returns websocket packet compression ratio statistics."""
        if self.bytes_sent_raw == 0:
            return 1.0
        return self.bytes_sent_compressed / self.bytes_sent_raw

    def compute_incremental_update(self, previous_state: Dict[str, Any], current_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Computes incremental additions to send diff structures rather than
        entire bulky payloads across the streams.
        """
        diff = {}
        for k, v in current_state.items():
            if k not in previous_state or previous_state[k] != v:
                diff[k] = v
        return diff

    def calculate_reconnect_backoff(self, retry_count: int, base_delay: float = 1.0, max_delay: float = 30.0) -> float:
        """Calculates reconnection delay using randomized exponential backoff."""
        import random
        delay = min(max_delay, base_delay * (2 ** retry_count))
        jitter = delay * 0.1
        return delay + random.uniform(-jitter, jitter)

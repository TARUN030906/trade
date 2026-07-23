import sys
import traceback
import time
from typing import Dict, Any, List

class PerformanceProfiler:
    """
    Captures live execution frames, thread dumps, and profiles slow code paths.
    """
    def __init__(self):
        self.profile_start_time = {}

    def start_section(self, section_name: str):
        """Starts timing a code section."""
        self.profile_start_time[section_name] = time.perf_counter()

    def end_section(self, section_name: str) -> float:
        """Ends timing and returns duration in ms."""
        start = self.profile_start_time.pop(section_name, None)
        if start is None:
            return 0.0
        return (time.perf_counter() - start) * 1000.0

    def capture_thread_dump(self) -> List[Dict[str, Any]]:
        """
        Dumps active thread stacks to identify lock contention and blocking processes.
        """
        thread_dump = []
        for thread_id, frame in sys._current_frames().items():
            stack = traceback.format_stack(frame)
            thread_dump.append({
                "thread_id": thread_id,
                "stack": stack,
                "top_frame": stack[-1] if stack else ""
            })
        return thread_dump

    def get_profiler_status(self) -> Dict[str, Any]:
        """Returns baseline profiling attributes."""
        return {
            "active_threads_count": len(sys._current_frames()),
            "python_version": sys.version,
            "recursion_limit": sys.getrecursionlimit()
        }

from typing import Dict, Any, List
from core.services.patterns.base import DetectedPattern

class HistoricalPatternTracker:
    """
    Tracks and analyzes observed pattern success rates, win rates,
    typical duration, and failure rates.
    """
    def __init__(self):
        # In-memory storage of observed pattern instances and their outcomes
        # Each item is a dict with {"pattern": DetectedPattern, "outcome": str} (success, failure, active)
        self.history: List[Dict[str, Any]] = []

    def record_occurrence(self, pattern: DetectedPattern, outcome: str = "active"):
        """Record a new pattern observation."""
        self.history.append({
            "id": pattern.id,
            "pattern_name": pattern.pattern_name,
            "pattern_type": pattern.pattern_type.value,
            "symbol": pattern.symbol,
            "timeframe": pattern.timeframe,
            "start_time": pattern.start_time,
            "end_time": pattern.end_time,
            "outcome": outcome,  # active, success, failure
            "duration_candles": pattern.end_index - pattern.start_index
        })

    def update_outcome(self, pattern_id: str, new_outcome: str):
        """Update the outcome (e.g. from active to success or failure)."""
        for item in self.history:
            if item["id"] == pattern_id:
                item["outcome"] = new_outcome
                break

    def get_statistics(self) -> Dict[str, Any]:
        """
        Aggregates Win Rate, Failure Rate, Occurrences, and Average Duration.
        """
        total = len(self.history)
        if total == 0:
            return {
                "total_occurrences": 0,
                "win_rate": 0.0,
                "failure_rate": 0.0,
                "average_duration_candles": 0.0,
                "by_pattern": {}
            }
            
        success_count = sum(1 for item in self.history if item["outcome"] == "success")
        failure_count = sum(1 for item in self.history if item["outcome"] == "failure")
        resolved = success_count + failure_count
        
        win_rate = float(success_count / resolved) if resolved > 0 else 0.5
        failure_rate = float(failure_count / resolved) if resolved > 0 else 0.5
        
        avg_dur = sum(item["duration_candles"] for item in self.history) / total
        
        # Break down stats by pattern name
        by_pattern = {}
        for item in self.history:
            name = item["pattern_name"]
            if name not in by_pattern:
                by_pattern[name] = {"total": 0, "success": 0, "failure": 0}
            by_pattern[name]["total"] += 1
            if item["outcome"] == "success":
                by_pattern[name]["success"] += 1
            elif item["outcome"] == "failure":
                by_pattern[name]["failure"] += 1

        pattern_breakdown = {}
        for name, counts in by_pattern.items():
            res_count = counts["success"] + counts["failure"]
            pattern_breakdown[name] = {
                "count": counts["total"],
                "win_rate": float(counts["success"] / res_count) if res_count > 0 else 0.5,
                "failure_rate": float(counts["failure"] / res_count) if res_count > 0 else 0.5
            }
            
        return {
            "total_occurrences": total,
            "win_rate": round(win_rate, 2),
            "failure_rate": round(failure_rate, 2),
            "average_duration_candles": round(avg_dur, 1),
            "pattern_breakdown": pattern_breakdown
        }

# Global historical tracker instance
historical_tracker = HistoricalPatternTracker()

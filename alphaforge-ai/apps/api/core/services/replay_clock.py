from datetime import datetime, timezone
import time
import bisect
from typing import List, Dict, Any, Union, Optional

class SimulationClock:
    """
    SimulationClock manages the progression of virtual time in a deterministic
    and controllable fashion. Supports variable playback speed, pausing/resuming,
    stepping, and seeking.
    """
    def __init__(self, start_time: datetime, end_time: datetime, speed: float = 1.0):
        self.start_time = start_time
        self.end_time = end_time
        # Make sure both times are timezone-aware (UTC)
        if self.start_time.tzinfo is None:
            self.start_time = self.start_time.replace(tzinfo=timezone.utc)
        if self.end_time.tzinfo is None:
            self.end_time = self.end_time.replace(tzinfo=timezone.utc)
            
        self.virtual_time = self.start_time
        self.speed = speed  # Numeric multiplier, e.g. 1.0, 10.0, or "max"
        self.status = "paused"  # paused, playing, completed
        self.last_tick_real_time: Optional[float] = None

    def play(self) -> None:
        """Start or resume the clock."""
        if self.status == "completed":
            return
        if self.status != "playing":
            self.status = "playing"
            self.last_tick_real_time = time.time()

    def pause(self) -> None:
        """Pause the clock."""
        if self.status == "playing":
            self.adv_time(time.time())
            self.status = "paused"
            self.last_tick_real_time = None

    def set_speed(self, speed: Union[float, str]) -> None:
        """
        Set playback speed.
        Supports numeric speeds (0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 100.0)
        or special "max" string for maximum deterministic speed.
        """
        # If playing, update time up to now before modifying speed
        if self.status == "playing":
            self.adv_time(time.time())
        
        if isinstance(speed, str) and speed.lower() == "max":
            self.speed = "max"
        else:
            try:
                self.speed = float(speed)
            except ValueError:
                self.speed = 1.0

    def seek_to(self, timestamp: datetime) -> None:
        """Jump to a specific virtual timestamp."""
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        
        if timestamp < self.start_time:
            self.virtual_time = self.start_time
        elif timestamp > self.end_time:
            self.virtual_time = self.end_time
            self.status = "completed"
        else:
            self.virtual_time = timestamp
            if self.status == "completed":
                self.status = "paused"
        
        if self.status == "playing":
            self.last_tick_real_time = time.time()

    def adv_time(self, real_now: float) -> datetime:
        """
        Advance virtual time based on real elapsed time since last tick.
        Does not advance if PAUSED or COMPLETED or if speed is 'max' (which advances event-driven).
        """
        if self.status != "playing" or self.speed == "max":
            return self.virtual_time

        if self.last_tick_real_time is None:
            self.last_tick_real_time = real_now
            return self.virtual_time

        elapsed_real = real_now - self.last_tick_real_time
        self.last_tick_real_time = real_now

        # Multiply by speed factor to get virtual elapsed seconds
        virtual_elapsed_seconds = elapsed_real * self.speed
        new_virtual = self.virtual_time + datetime.timedelta(seconds=virtual_elapsed_seconds)

        if new_virtual >= self.end_time:
            self.virtual_time = self.end_time
            self.status = "completed"
            self.last_tick_real_time = None
        else:
            self.virtual_time = new_virtual

        return self.virtual_time

    def step_forward(self, seconds: float) -> None:
        """Manually advance virtual time by a fixed amount of seconds."""
        self.seek_to(self.virtual_time + datetime.timedelta(seconds=seconds))

    def step_backward(self, seconds: float) -> None:
        """Manually backtrack virtual time by a fixed amount of seconds."""
        self.seek_to(self.virtual_time - datetime.timedelta(seconds=seconds))


class ReplayTimelineManager:
    """
    ReplayTimelineManager organizes historical events chronologically
    and yields them as virtual time progresses. Works with is_running SimulationClocks.
    """
    def __init__(self):
        # Sorted list of event dictionaries.
        # Format: {"timestamp": datetime (aware), "event_type": str, "data": dict}
        self.events: List[Dict[str, Any]] = []
        self.pointer: int = 0  # Points to the next event to process

    def clear(self) -> None:
        """Empty the timeline."""
        self.events.clear()
        self.pointer = 0

    def add_events(self, new_events: List[Dict[str, Any]]) -> None:
        """Add new events, making sure they are timezone-aware and sorting them."""
        for ev in new_events:
            ts = ev["timestamp"]
            if ts.tzinfo is None:
                ev["timestamp"] = ts.replace(tzinfo=timezone.utc)
            
        self.events.extend(new_events)
        # Sort chronologically by timestamp
        self.events.sort(key=lambda x: x["timestamp"])
        self.pointer = 0  # Re-evaluation of pointer required when timeline changes

    def seek_to(self, timestamp: datetime) -> None:
        """Find the index representing the timeline position at timestamp."""
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
            
        timestamps = [ev["timestamp"] for ev in self.events]
        # Find index where timestamp would fit
        self.pointer = bisect.bisect_left(timestamps, timestamp)

    def get_events_up_to(self, target_time: datetime) -> List[Dict[str, Any]]:
        """
        Advance pointer and return all events with timestamp <= target_time.
        """
        if target_time.tzinfo is None:
            target_time = target_time.replace(tzinfo=timezone.utc)
            
        extracted_events = []
        n = len(self.events)
        while self.pointer < n and self.events[self.pointer]["timestamp"] <= target_time:
            extracted_events.append(self.events[self.pointer])
            self.pointer += 1
        return extracted_events

    def get_next_event_time(self) -> Optional[datetime]:
        """Get the timestamp of the very next event in the timeline."""
        if self.pointer < len(self.events):
            return self.events[self.pointer]["timestamp"]
        return None
import datetime  # Ensure datetime module functions are available

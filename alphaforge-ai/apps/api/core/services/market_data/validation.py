import logging
from datetime import datetime, time, timezone
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger(__name__)

class ValidationEngine:
    """
    Validates tick properties.
    Ensures correct timelines, filters spikes, drops duplicates, and validates prices.
    """
    def __init__(self):
        # Cache of last processed timestamp and price per symbol key to check sequences
        # Key format: "exchange:symbol"
        self._last_tick_state: Dict[str, Tuple[datetime, float, int]] = {}

    def validate(self, normalized_tick: Dict[str, Any]) -> bool:
        """
        Validates the tick data. Returns True if valid, False if it should be dismissed.
        """
        try:
            key = f"{normalized_tick['exchange']}:{normalized_tick['symbol']}"
            price = normalized_tick["last_price"]
            volume = normalized_tick["volume"]
            timestamp = normalized_tick["timestamp"]

            # 1. Price checks
            if price <= 0:
                logger.debug(f"Validation failure for {key}: Price ({price}) <= 0")
                return False

            # 2. Volume checks
            if volume < 0:
                logger.debug(f"Validation failure for {key}: Volume ({volume}) < 0")
                return False

            # 3. Order constraint checks (out-of-order & duplicate filter)
            if key in self._last_tick_state:
                last_time, last_price, last_vol = self._last_tick_state[key]
                
                # Check for out-of-order ticks
                if timestamp < last_time:
                    logger.debug(f"Validation warning: Out of order tick dropped for {key}. Cur: {timestamp}, Last: {last_time}")
                    return False
                
                # Check for duplicate events (same timestamp, price & volume)
                if timestamp == last_time and price == last_price and volume == last_vol:
                    return False

            # 4. Ridiculous price spike check (e.g. > 90% change in a single tick)
            if key in self._last_tick_state:
                _, last_price, _ = self._last_tick_state[key]
                diff_pct = abs(price - last_price) / last_price
                if diff_pct > 0.90:  # 90% single tick price swing is highly indicative of provider glitch
                    logger.warning(f"Spot price anomalous spike detected on {key}: {last_price} -> {price}. Dropping tick.")
                    return False

            # 5. Trading Session boundary verification (Exchange-specific check if needed)
            if not self._is_within_trading_hours(normalized_tick["exchange"], timestamp):
                logger.debug(f"Tick received outside market hours for {key} at {timestamp}")
                # We log but might not discard mock data for ease of local testing
                if normalized_tick["provider"] != "MOCK_PROVIDER":
                    return False

            # Store the state for subsequent validation cycles
            self._last_tick_state[key] = (timestamp, price, volume)
            return True
            
        except Exception as e:
            logger.error(f"Error validating tick {normalized_tick}: {str(e)}", exc_info=True)
            return False

    def _is_within_trading_hours(self, exchange: str, dt: datetime) -> bool:
        """
        Validate if the timestamp falls inside valid exchange trading hours.
        """
        # Convert to local market timezone if necessary
        # For NSE/BSE: 09:15 to 15:30 IST weekdays
        if exchange in ["NSE", "BSE"]:
            # Standard IST offset is UTC+5:30
            # Convert to Indian Standard Time coordinate
            ist_time = dt.astimezone(timezone.utc) # For simplicity, standard IST range is Weekdays 03:45 AM UTC to 10:00 AM UTC
            
            # Day 0=Monday, 6=Sunday
            if ist_time.weekday() >= 5:
                return False
                
            time_val = ist_time.time()
            start = time(3, 45) # 09:15 IST
            end = time(10, 0)   # 15:30 IST
            return start <= time_val <= end
            
        return True # Default to True for global market models / crypto / mock feeds

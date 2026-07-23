import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class NormalizationEngine:
    """
    Normalizes feed provider data payloads to standard target structures.
    Formats symbols, standardizes exchanges, and converts dates to UTC tz-aware datetime models.
    """
    def __init__(self):
        self.exchange_mapping = {
            "nse": "NSE",
            "bse": "BSE",
            "nasdaq": "NASDAQ",
            "nyse": "NYSE",
            "mcx": "MCX",
        }

    def normalize(self, raw_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            symbol = raw_data.get("symbol", "").strip().upper()
            if not symbol:
                return None

            raw_ex = raw_data.get("exchange", "").strip().lower()
            exchange = self.exchange_mapping.get(raw_ex, raw_ex.upper())

            # Parse and normalize timestamp to timezone-aware UTC datetime
            raw_ts = raw_data.get("timestamp")
            if isinstance(raw_ts, str):
                # Handle standard ISO formats, replace Z with offset
                clean_ts = raw_ts.replace("Z", "+00:00")
                dt = datetime.fromisoformat(clean_ts)
            elif isinstance(raw_ts, (int, float)):
                dt = datetime.fromtimestamp(raw_ts, tz=timezone.utc)
            elif isinstance(raw_ts, datetime):
                dt = raw_ts
            else:
                dt = datetime.now(timezone.utc)

            # Enforce UTC timezone association
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                dt = dt.astimezone(timezone.utc)

            return {
                "symbol": symbol,
                "exchange": exchange,
                "timestamp": dt,
                "last_price": float(raw_data["last_price"]),
                "volume": int(raw_data.get("volume", 0)),
                "bid_price": float(raw_data["bid_price"]) if raw_data.get("bid_price") is not None else None,
                "bid_qty": int(raw_data["bid_qty"]) if raw_data.get("bid_qty") is not None else None,
                "ask_price": float(raw_data["ask_price"]) if raw_data.get("ask_price") is not None else None,
                "ask_qty": int(raw_data["ask_qty"]) if raw_data.get("ask_qty") is not None else None,
                "provider": raw_data.get("provider", "UNKNOWN"),
            }
        except Exception as e:
            logger.warning(f"Failed to normalize raw tick: {raw_data}. Error: {str(e)}")
            return None

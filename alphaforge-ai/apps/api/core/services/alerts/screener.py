from typing import List, Dict, Any, Optional
import polars as pl
from .compiler import RuleCompiler

class ScreenerService:
    @staticmethod
    def run_built_in_screener(
        screener_type: str, 
        market_stats: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Runs built-in screeners (e.g. TOP_GAINERS, BREAKOUTS, HIGH_IV) on market metrics dataframe.
        """
        if not market_stats:
            return []

        # Convert to polars DataFrame for low-latency scanning
        df = pl.DataFrame(market_stats)
        s_type = screener_type.upper()

        if s_type == "TOP_GAINERS":
            # Sort by pct_change descending
            if "change_pct" in df.columns:
                df = df.sort("change_pct", descending=True)
            elif "close" in df.columns and "open" in df.columns:
                df = df.with_columns(
                    ((pl.col("close") - pl.col("open")) / pl.col("open")).alias("change_pct")
                ).sort("change_pct", descending=True)
            return df.head(10).to_dicts()

        elif s_type == "TOP_LOSERS":
            if "change_pct" in df.columns:
                df = df.sort("change_pct", descending=False)
            elif "close" in df.columns and "open" in df.columns:
                df = df.with_columns(
                    ((pl.col("close") - pl.col("open")) / pl.col("open")).alias("change_pct")
                ).sort("change_pct", descending=False)
            return df.head(10).to_dicts()

        elif s_type == "HIGH_VOLUME":
            if "volume" in df.columns:
                # Screen assets where volume is greater than 2x its average volume
                if "avg_volume" in df.columns:
                    df = df.filter(pl.col("volume") > (pl.col("avg_volume") * 2.0))
                df = df.sort("volume", descending=True)
            return df.to_dicts()

        elif s_type == "BREAKOUTS":
            # Close prices above high of 20 periods
            if "close" in df.columns and "high_20" in df.columns:
                df = df.filter(pl.col("close") > pl.col("high_20"))
            return df.to_dicts()

        elif s_type == "BREAKDOWNS":
            # Close prices below low of 20 periods
            if "close" in df.columns and "low_20" in df.columns:
                df = df.filter(pl.col("close") < pl.col("low_20"))
            return df.to_dicts()

        elif s_type == "BULLISH_PATTERNS":
            # Filter where pattern indicates bullish signal (e.g. pattern = 1)
            if "pattern_signal" in df.columns:
                df = df.filter(pl.col("pattern_signal") > 0)
            return df.to_dicts()

        elif s_type == "BEARISH_PATTERNS":
            if "pattern_signal" in df.columns:
                df = df.filter(pl.col("pattern_signal") < 0)
            return df.to_dicts()

        elif s_type == "HIGH_IV":
            if "iv" in df.columns:
                # Sort options/instruments by Implied Volatility
                df = df.sort("iv", descending=True)
            return df.head(10).to_dicts()

        elif s_type == "LOW_IV":
            if "iv" in df.columns:
                df = df.sort("iv", descending=False)
            return df.head(10).to_dicts()

        elif s_type in ("OI_BUILDUP", "OI_BUILD_UP"):
            if "open_interest_change" in df.columns:
                df = df.filter(pl.col("open_interest_change") > 0.05).sort("open_interest_change", descending=True)
            return df.to_dicts()

        elif s_type in ("PCR_EXTREMES", "PCR"):
            if "pcr" in df.columns:
                df = df.filter((pl.col("pcr") > 1.4) | (pl.col("pcr") < 0.6))
            return df.to_dicts()

        # Fallback return
        return market_stats

    @staticmethod
    def run_custom_screener(
        expression: str,
        market_stats: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Runs a user custom screener expression on the dataset list.
        """
        if not market_stats:
            return []

        try:
            eval_fn = RuleCompiler.compile(expression)
            matches = []
            for item in market_stats:
                # Evaluate expression against item context
                if eval_fn(item):
                    matches.append(item)
            return matches
        except Exception as e:
            # If compile fails or evaluation error
            return []


class WatchlistMonitor:
    def __init__(self):
        # Maps watchlist_id -> list of instruments
        self._watchlists: Dict[str, List[str]] = {}

    def update_watchlist(self, wl_id: str, symbols: List[str]) -> None:
        self._watchlists[wl_id] = symbols

    def get_watchlist(self, wl_id: str) -> List[str]:
        return self._watchlists.get(wl_id, [])

    def scan_watchlist(
        self,
        wl_id: str,
        screener_type: str,
        price_records: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Filters price records to target symbols in watchlist, then runs screener.
        """
        symbols = self.get_watchlist(wl_id)
        if not symbols:
            return []

        # Filter records for watchlist symbols
        filtered_records = [r for r in price_records if r.get("symbol") in symbols]
        
        return ScreenerService.run_built_in_screener(screener_type, filtered_records)

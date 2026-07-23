import json
import numpy as np
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional

class CountryManager:
    COUNTRIES = {
        "US": {"name": "United States", "region": "North America", "currency": "USD"},
        "IN": {"name": "India", "region": "South Asia", "currency": "INR"},
        "EU": {"name": "European Union", "region": "Eurozone", "currency": "EUR"},
        "GB": {"name": "United Kingdom", "region": "Europe", "currency": "GBP"},
        "JP": {"name": "Japan", "region": "East Asia", "currency": "JPY"},
        "CN": {"name": "China", "region": "East Asia", "currency": "CNY"},
        "AU": {"name": "Australia", "region": "Oceania", "currency": "AUD"},
        "CA": {"name": "Canada", "region": "North America", "currency": "CAD"},
        "EM": {"name": "Emerging Markets", "region": "Global", "currency": "USD"}
    }

    @staticmethod
    def get_country_info(code: str) -> Optional[Dict[str, Any]]:
        return CountryManager.COUNTRIES.get(code.upper())


class IndicatorManager:
    CATEGORIES = {
        "GDP": {"importance": "HIGH", "units": "YoY %", "desc": "Gross Domestic Product Growth"},
        "CPI": {"importance": "HIGH", "units": "YoY %", "desc": "Consumer Price Index Inflation"},
        "PPI": {"importance": "MEDIUM", "units": "YoY %", "desc": "Producer Price Index"},
        "INTEREST_RATE": {"importance": "HIGH", "units": "%", "desc": "Central Bank Interest Rate Decision"},
        "PMI": {"importance": "MEDIUM", "units": "Index", "desc": "Purchasing Managers Index"},
        "UNEMPLOYMENT": {"importance": "HIGH", "units": "%", "desc": "Unemployment Rate"},
        "INFLATION": {"importance": "HIGH", "units": "YoY %", "desc": "Inflation Rate"},
        "RETAIL_SALES": {"importance": "MEDIUM", "units": "MoM %", "desc": "Retail Sales Growth"},
        "INDUSTRIAL_PROD": {"importance": "MEDIUM", "units": "YoY %", "desc": "Industrial Production Growth"},
        "TRADE_BALANCE": {"importance": "MEDIUM", "units": "USD B", "desc": "Trade Balance Sheet Surplus/Deficit"}
    }

    @staticmethod
    def get_indicator_info(event_type: str) -> Optional[Dict[str, Any]]:
        return IndicatorManager.CATEGORIES.get(event_type.upper())


class EventNormalizationEngine:
    @staticmethod
    def normalize_release(raw: Dict[str, Any]) -> Dict[str, Any]:
        """
        Cleans and normalizes incoming raw economic releases.
        """
        event_type = raw.get("event_type", "GDP").upper()
        country_code = raw.get("country", "US").upper()
        
        country_info = CountryManager.get_country_info(country_code) or {"name": "United States", "region": "North America"}
        indicator_info = IndicatorManager.get_indicator_info(event_type) or {"importance": "MEDIUM", "units": "%"}

        # Normalize floats safely
        prev = raw.get("previous_value")
        cons = raw.get("consensus_estimate")
        act = raw.get("actual_value")

        return {
            "event_id": raw.get("event_id", f"evt_{country_code.lower()}_{event_type.lower()}_{int(datetime.now().timestamp())}"),
            "event_type": event_type,
            "country": country_info["name"],
            "region": country_info["region"],
            "scheduled_timestamp": raw.get("scheduled_timestamp", datetime.now(timezone.utc)),
            "release_timestamp": raw.get("release_timestamp", datetime.now(timezone.utc)),
            "previous_value": float(prev) if prev is not None else None,
            "consensus_estimate": float(cons) if cons is not None else None,
            "actual_value": float(act) if act is not None else None,
            "revision_history": raw.get("revision_history", []),
            "importance_level": raw.get("importance_level", indicator_info["importance"]),
            "data_source": raw.get("data_source", "AlphaForge Normalizer")
        }


class MacroAnalyticsEngine:
    @staticmethod
    def calculate_surprise(actual: Optional[float], consensus: Optional[float], historical_values: List[float] = None) -> Optional[float]:
        """
        Calculates standardized surprise index: (Actual - Consensus) / StdDev.
        If no historical stddev is available, uses a simplified percentage surprise or defaults.
        """
        if actual is None or consensus is None:
            return 0.0
            
        diff = actual - consensus
        if historical_values and len(historical_values) > 1:
            std = float(np.std(historical_values))
            if std > 0:
                return float(diff / std)
                
        # Fallback to simple difference relative to consensus if consensus is non-zero
        if consensus != 0:
            return float(diff / abs(consensus))
        return float(diff)

    @staticmethod
    def generate_revision_record(old_val: float, new_val: float, statement_period: str) -> Dict[str, Any]:
        return {
            "revised_at": datetime.now(timezone.utc).isoformat(),
            "period": statement_period,
            "old_value": old_val,
            "new_value": new_val,
            "magnitude": round(float(new_val - old_val), 4)
        }


class ImpactAnalysisEngine:
    @staticmethod
    def map_affected_assets(event_type: str) -> List[str]:
        event_type = event_type.upper()
        if event_type in ["GDP", "INTEREST_RATE", "INFLATION", "CPI"]:
            return ["Equities", "Forex", "Bonds", "Volatility", "Options"]
        if event_type in ["PMI", "RETAIL_SALES", "INDUSTRIAL_PROD"]:
            return ["Equities", "Forex", "Indices"]
        if event_type in ["TRADE_BALANCE"]:
            return ["Forex", "Bonds", "Commodities"]
        return ["Equities", "Forex"]

    @staticmethod
    def estimate_market_reactions(surprise: float, importance: str, event_type: str) -> Dict[str, Any]:
        """
        Returns estimated impact pips, yield changes, and volatility spikes.
        """
        abs_surprise = abs(surprise)
        importance = importance.upper()
        
        # Scaling volatility factor
        base_vola = 2.0 if importance == "LOW" else (5.0 if importance == "MEDIUM" else 10.0)
        vola_score = min(10.0, float(base_vola * (1.0 + abs_surprise)))
        
        # Forex reactions in pips
        forex_pips = float((30.0 if importance == "HIGH" else 10.0) * surprise)
        
        # Bond yield shift (bps)
        yield_shift = float((5.0 if importance == "HIGH" else 1.5) * surprise)

        return {
            "volatility_score": round(vola_score, 1),
            "forex_pips": round(forex_pips, 1),
            "bond_yield_bps": round(yield_shift, 2),
            "equity_shock_pct": round(float((0.5 if importance == "HIGH" else 0.1) * surprise), 3)
        }


class CalendarAlertManager:
    @staticmethod
    def should_trigger_alert(event: Dict[str, Any]) -> bool:
        """
        Determines if an event release warrants a high priority alert.
        Triggers on:
        1. HIGH importance events.
        2. Events with surprise index magnitude > 2.0.
        """
        importance = event.get("importance_level", "MEDIUM").upper()
        surprise = abs(event.get("surprise_index", 0.0))
        
        if importance == "HIGH":
            return True
        if surprise >= 2.0:
            return True
        return False

    @staticmethod
    def generate_alert_payload(event: Dict[str, Any]) -> Dict[str, Any]:
        surprise = event.get("surprise_index", 0.0)
        direction = "UPWARD SURPRISE" if surprise > 0 else "DOWNWARD SURPRISE" if surprise < 0 else "AS EXPECTED"

        return {
            "alert_id": f"alert_{event.get('event_id', 'unknown')}",
            "title": f"Macro Alert: {event.get('country')} {event.get('event_type')} Released",
            "message": f"Actual {event.get('actual_value')} vs Consensus {event.get('consensus_estimate')}. Direction: {direction}.",
            "importance": event.get("importance_level"),
            "surprise_index": float(surprise),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


class MacroDataCache:
    _cache = {}

    @classmethod
    def write_timeline(cls, symbol_key: str, events: List[Dict[str, Any]]):
        cls._cache[symbol_key] = json.dumps(events)

    @classmethod
    def read_timeline(cls, symbol_key: str) -> Optional[List[Dict[str, Any]]]:
        data = cls._cache.get(symbol_key)
        if data:
            return json.loads(data)
        return None

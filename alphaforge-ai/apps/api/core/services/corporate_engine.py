import json
import numpy as np
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional

class CorporateEventNormalizer:
    @staticmethod
    def normalize(raw: Dict[str, Any]) -> Dict[str, Any]:
        """
        Cleans and normalizes incoming announce records.
        """
        category = raw.get("event_category", "EARNINGS").upper()
        subtype = raw.get("event_subtype", "REVENUE_SURPRISE").upper()
        company_id = raw.get("company_id", "UNKNOWN").upper()
        
        # Base values
        raw_vals = raw.get("raw_values", {})
        ests = raw.get("estimates", {})
        acts = raw.get("actuals", {})

        return {
            "event_id": raw.get("event_id", f"evt_{company_id.lower()}_{category.lower()}_{int(datetime.now().timestamp())}"),
            "company_id": company_id,
            "security_id": raw.get("security_id", f"{company_id}_EQ"),
            "event_category": category,
            "event_subtype": subtype,
            "announcement_timestamp": raw.get("announcement_timestamp", datetime.now(timezone.utc)),
            "effective_date": raw.get("effective_date", datetime.now(timezone.utc) + timedelta(days=15)),
            "filing_id": raw.get("filing_id"),
            "raw_values": raw_vals,
            "estimates": ests,
            "actuals": acts,
            "ownership_changes": raw.get("ownership_changes", {}),
            "insider_activity": raw.get("insider_activity", {}),
            "event_status": raw.get("event_status", "DECLARED").upper(),
            "confidence_score": float(raw.get("confidence_score", 1.0)),
            "data_source": raw.get("data_source", "Exchange Announcements API")
        }


class CorporateEventGraph:
    """
    Connects related events into dependency sequences (e.g. revision of, completion of).
    """
    @staticmethod
    def link_events(parent_id: str, child_id: str, rel_type: str) -> Dict[str, Any]:
        return {
            "source": parent_id,
            "target": child_id,
            "relationship": rel_type, # "REVISION", "COMPLETION", "EXECUTION"
            "linked_at": datetime.now(timezone.utc).isoformat()
        }


class EarningsManager:
    @staticmethod
    def calculate_surprises(actuals: Dict[str, Any], estimates: Dict[str, Any]) -> Dict[str, Any]:
        """
        Computes Revenue and EPS surprises metrics.
        """
        rev_act = actuals.get("revenue")
        rev_est = estimates.get("revenue_consensus")
        eps_act = actuals.get("eps")
        eps_est = estimates.get("eps_consensus")

        surprise_metrics = {}

        if rev_act is not None and rev_est is not None and rev_est > 0:
            rev_surprise_pct = float(((rev_act - rev_est) / rev_est) * 100)
            surprise_metrics["revenue_surprise_pct"] = round(rev_surprise_pct, 2)
        
        if eps_act is not None and eps_est is not None:
            if eps_est != 0:
                eps_surprise_pct = float(((eps_act - eps_est) / abs(eps_est)) * 100)
                surprise_metrics["eps_surprise_pct"] = round(eps_surprise_pct, 2)
            else:
                surprise_metrics["eps_surprise_pct"] = float(eps_act)

        # Standard surprise index fallback
        surprise_metrics["surprise_index"] = round(
            float(
                (surprise_metrics.get("eps_surprise_pct", 0) + surprise_metrics.get("revenue_surprise_pct", 0)) / 2.0
            ),
            2
        )
        return surprise_metrics

    @staticmethod
    def calculate_beat_rate(historical_surprises: List[Dict[str, Any]]) -> float:
        """
        Calculates beat rate ratio.
        """
        if not historical_surprises:
            return 0.0
        beats = sum(1 for item in historical_surprises if (item.get("eps_surprise_pct", 0.0) > 0.0 or item.get("revenue_surprise_pct", 0.0) > 0.0))
        return round(float(beats / len(historical_surprises)), 2)


class CorporateActionManager:
    @staticmethod
    def calculate_dividend_yield(dividend_per_share: float, stock_price: float) -> float:
        if stock_price <= 0:
            return 0.0
        return round(float(dividend_per_share / stock_price), 4)

    @staticmethod
    def calculate_split_multiplier(ratio_from: int, ratio_to: int) -> float:
        """
        e.g., 5-for-1 split returns 0.2 adjustment.
        """
        if ratio_from <= 0 or ratio_to <= 0:
            return 1.0
        return float(ratio_from / ratio_to)


class OwnershipManager:
    @staticmethod
    def calculate_shareholding_drift(current: Dict[str, float], previous: Dict[str, float]) -> Dict[str, float]:
        """
        Finds drift differences in promoter, retail, mutual fund percentages.
        """
        drift = {}
        for key in ["promoters", "institutional", "foreign", "retail", "mutual_funds"]:
            curr = current.get(key, 0.0)
            prev = previous.get(key, 0.0)
            drift[f"{key}_change"] = round(float(curr - prev), 3)
        return drift


class InsiderActivityManager:
    @staticmethod
    def aggregate_filings(filings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Groups director / executive buys or sales.
        """
        total_buy_shares = 0
        total_buy_value = 0.0
        total_sell_shares = 0
        total_sell_value = 0.0

        for f in filings:
            shares = f.get("shares_traded", 0)
            price = f.get("price", 0.0)
            trade_type = f.get("direction", "BUY").upper()

            if trade_type == "BUY":
                total_buy_shares += shares
                total_buy_value += (shares * price)
            elif trade_type == "SELL":
                total_sell_shares += shares
                total_sell_value += (shares * price)

        return {
            "total_buy_shares": total_buy_shares,
            "total_buy_value": round(total_buy_value, 2),
            "total_sell_shares": total_sell_shares,
            "total_sell_value": round(total_sell_value, 2),
            "net_shares": total_buy_shares - total_sell_shares,
            "net_value": round(total_buy_value - total_sell_value, 2)
        }


class ImpactAnalyticsEngine:
    @staticmethod
    def evaluate_market_shock(
        surprise_idx: float,
        event_category: str,
        avg_volume_30d: float = 1000000.0
    ) -> Dict[str, Any]:
        """
        Computes corporate shock indicator and asset class pips/yields reaction projections.
        """
        abs_surprise = abs(surprise_idx)
        
        # Gap return
        gap_pct = float(abs_surprise * (0.8 if event_category == "EARNINGS" else 0.4))
        
        # Intraday reaction limits
        intraday_return = float(surprise_idx * (1.2 if event_category == "EARNINGS" else 0.5))
        
        # Volatility index score
        vol_score = min(10.0, float(3.0 * (1.0 + abs_surprise)))
        
        # Volume Shock multiplier
        vol_mult = float(1.2 + (abs_surprise * 0.9))
        
        # Trend persistence length (days)
        persistence = int(min(15, max(1, round(3 * abs_surprise))))

        return {
            "gap_pct": round(gap_pct, 2),
            "intraday_return_pct": round(intraday_return, 2),
            "volatility_score": round(vol_score, 1),
            "volume_multiplier": round(vol_mult, 2),
            "persistence_days": persistence,
            "sector_spillover_pct": round(float(gap_pct * 0.15), 3)
        }

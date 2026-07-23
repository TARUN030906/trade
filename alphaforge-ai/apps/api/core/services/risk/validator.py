import logging
from typing import Dict, Any, Tuple
from datetime import datetime

logger = logging.getLogger("alphaforge-api.risk")

class PreTradeRiskValidator:
    @staticmethod
    def validate_order(
        order_intent: Dict[str, Any],
        account_summary: Dict[str, Any],
        existing_positions: list,
        daily_cumulative_loss: float = 0.0,
        settings: Dict[str, Any] = None
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Validates trade intents before executing order routing.
        Returns:
            (is_approved: bool, reason: str, logs: dict)
        """
        logs = {}
        rules = settings or {
            "max_position_size": 50000.0,      # Max USD or currency value of a single position
            "max_order_size": 20000.0,         # Max USD value of one order
            "exposure_limit": 150000.0,        # Combined position exposure across account
            "daily_loss_limit": 5000.0,        # Daily loss hard stop
            "concentration_pct_limit": 0.40,   # Max 40% of portfolio value per ticker
            "market_hours_only": True
        }

        symbol = order_intent["symbol"]
        qty = float(order_intent["quantity"])
        price = float(order_intent["price"])
        side = order_intent["side"].upper()
        order_value = qty * price
        
        # 1. Price/Qty Validation
        if qty <= 0 or price <= 0:
            return False, "Invalid price or quantity", {"code": "INVALID_PARAMS"}

        # 2. Maximum Order Size check
        logs["order_value"] = order_value
        if order_value > rules["max_order_size"]:
            return False, f"Order size limit breach: {order_value} exceeds limit {rules['max_order_size']}", {"code": "ORDER_SIZE_LIMIT_BREACH"}

        # 3. Available Margin check
        available_margin = float(account_summary.get("available", 0.0))
        logs["available_margin"] = available_margin
        if order_value > available_margin:
            return False, f"Insufficient margin: Required {order_value}, Available {available_margin}", {"code": "INSUFFICIENT_MARGIN"}

        # 4. Maximum Position Size & Portfolio Concentration check
        current_ticker_value = 0.0
        portfolio_total_value = available_margin
        
        for pos in existing_positions:
            pos_qty = float(pos.get("quantity", 0.0))
            pos_price = float(pos.get("average_price", 0.0) or pos.get("average_entry_price", 0.0))
            pos_val = abs(pos_qty * pos_price)
            portfolio_total_value += pos_val
            if pos.get("symbol") == symbol:
                current_ticker_value = pos_val

        potential_new_ticker_value = current_ticker_value
        if side == "BUY":
            potential_new_ticker_value += order_value
            portfolio_total_value += order_value
        else:
            potential_new_ticker_value = abs(current_ticker_value - order_value)

        logs["potential_new_value"] = potential_new_ticker_value
        if potential_new_ticker_value > rules["max_position_size"]:
            return False, f"Position size breach: Ticker size {potential_new_ticker_value} exceeds limit {rules['max_position_size']}", {"code": "MAX_POSITION_SIZE_BREACH"}

        # Concentration check
        if portfolio_total_value > 0:
            concentration = potential_new_ticker_value / portfolio_total_value
            logs["concentration_ratio"] = concentration
            if concentration > rules["concentration_pct_limit"]:
                return False, f"Portfolio concentration breach: {concentration * 100:.1f}% exceeds limit {rules['concentration_pct_limit'] * 100:.1f}%", {"code": "CONCENTRATION_BREACH"}

        # 5. Daily Cumulative Loss hard stop
        logs["daily_cumulative_loss"] = daily_cumulative_loss
        if daily_cumulative_loss >= rules["daily_loss_limit"]:
            return False, f"Daily cumulative loss ceiling reached: loss of {daily_cumulative_loss} >= limit {rules['daily_loss_limit']}", {"code": "DAILY_LOSS_LIMIT_REACHED"}

        # 6. Trading Hours Check
        if rules["market_hours_only"]:
            current_time = datetime.now()
            # Simulate basic market hours (e.g. 09:15 - 15:30 or 09:30 - 16:00)
            # For backtesting/dev simplicity we allow Monday-Friday, hours: 9 to 16.
            if current_time.weekday() >= 5: # Saturday/Sunday
                return False, f"Market is closed: Day of week {current_time.weekday()}", {"code": "MARKET_CLOSED_WEEKEND"}
            if current_time.hour < 9 or current_time.hour >= 16:
                return False, f"Market is closed: Current hour {current_time.hour}", {"code": "MARKET_CLOSED_HOURS"}

        return True, "Approved", {"code": "RISK_APPROVED"}

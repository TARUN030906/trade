import asyncio
import random
from typing import Tuple, Optional
from .models import OMSOrder, OrderStatus, OrderType, OrderSide, SimulationSettings

class ExecutionSimulator:
    def __init__(self, settings: Optional[SimulationSettings] = None):
        self.settings = settings or SimulationSettings()

    def update_settings(self, settings: SimulationSettings):
        self.settings = settings

    async def simulate_execution_delay(self):
        """Simulates latency queue delay for submitting/filling orders."""
        if not self.settings.enabled:
            return
            
        latency_ms = random.randint(self.settings.latency_min_ms, self.settings.latency_max_ms)
        await asyncio.sleep(latency_ms / 1000.0)

    def simulate_fill(
        self,
        order: OMSOrder,
        current_price: float,
        bid_price: float,
        ask_price: float
    ) -> Tuple[float, float, float, float]:
        """
        Simulates filling of an order based on current market tick prices.
        Returns: Tuple[filled_quantity, average_fill_price, slippage_amount, commission_amount]
        """
        if not self.settings.enabled:
            # Direct instant execution with no delay/slippage/comms
            return order.remaining_quantity, current_price, 0.0, 0.0

        # Check random failures/rejections simulation
        if self.settings.random_rejections and random.random() < 0.005:  # 0.5% rejection chance
            return 0.0, 0.0, 0.0, 0.0

        # Determine reference price based on side
        market_price = ask_price if order.side == OrderSide.BUY else bid_price

        # Check triggers for limit/stop orders
        should_fill = False
        limit_price = order.price

        if order.type == OrderType.MARKET:
            should_fill = True
            
        elif order.type == OrderType.LIMIT:
            if order.side == OrderSide.BUY and market_price <= limit_price:
                should_fill = True
            elif order.side == OrderSide.SELL and market_price >= limit_price:
                should_fill = True
                
        elif order.type in (OrderType.STOP, OrderType.STOP_LIMIT):
            stop_price = order.stop_price
            if stop_price is not None:
                if order.side == OrderSide.BUY and market_price >= stop_price:
                    should_fill = True
                elif order.side == OrderSide.SELL and market_price <= stop_price:
                    should_fill = True
            # For Stop Limit order, if stop price is triggered, it behaves like a Limit order.
            if should_fill and order.type == OrderType.STOP_LIMIT:
                # If trigger happened but market price is worse than limit price, do not fill
                if limit_price is not None:
                    if order.side == OrderSide.BUY and market_price > limit_price:
                        should_fill = False
                    elif order.side == OrderSide.SELL and market_price < limit_price:
                        should_fill = False

        elif order.type == OrderType.TRAILING_STOP:
            # Trailing stop update high-water-mark logic
            if order.high_water_mark is None:
                order.high_water_mark = current_price
            else:
                if order.side == OrderSide.BUY:
                    # Trailing buy: high-water mark tracks the lowest price
                    order.high_water_mark = min(order.high_water_mark, current_price)
                else:
                    # Trailing sell: high-water mark tracks the highest price
                    order.high_water_mark = max(order.high_water_mark, current_price)

            # Check trigger condition
            if order.side == OrderSide.BUY:
                trigger_price = order.high_water_mark + (order.trailing_amount or (order.high_water_mark * (order.trailing_percent or 0.0) / 100.0))
                if current_price >= trigger_price:
                    should_fill = True
            else:
                trigger_price = order.high_water_mark - (order.trailing_amount or (order.high_water_mark * (order.trailing_percent or 0.0) / 100.0))
                if current_price <= trigger_price:
                    should_fill = True

        if not should_fill:
            return 0.0, 0.0, 0.0, 0.0

        # Calculate quantities
        qty_to_fill = order.remaining_quantity
        if self.settings.match_partial and order.type != OrderType.MARKET:
            # Randomly simulate partial fills for non-market orders in sim mode
            if random.random() < 0.20:
                qty_to_fill = round(order.remaining_quantity * random.uniform(0.3, 0.8), 2)
                if qty_to_fill < 1.0:
                    qty_to_fill = order.remaining_quantity
                    
        # Apply slippage
        # Market orders get bid-ask spread slippage + random slippage rate
        slippage_pct = self.settings.slippage_rate_pct / 100.0
        slippage_amt = market_price * slippage_pct * random.uniform(0.5, 1.5)
        
        if order.side == OrderSide.BUY:
            fill_price = market_price + slippage_amt
        else:
            fill_price = market_price - slippage_amt
            
        # Stop check limits
        if order.type in (OrderType.LIMIT, OrderType.STOP_LIMIT) and limit_price is not None:
            # If buying, we can't fill above limit price. If selling, we can't fill below limit price.
            if order.side == OrderSide.BUY:
                fill_price = min(fill_price, limit_price)
            else:
                fill_price = max(fill_price, limit_price)

        # Calculate commission
        value = qty_to_fill * fill_price
        comm_pct = self.settings.fee_rate_pct / 100.0
        commission = value * comm_pct

        return float(qty_to_fill), float(fill_price), float(slippage_amt * qty_to_fill), float(commission)

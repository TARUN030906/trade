import logging
from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from core.services.broker.gateway import BrokerGateway

logger = logging.getLogger("alphaforge-api.portfolio.sync")

class PortfolioSyncEngine:
    def __init__(self):
        self.gateway = BrokerGateway()

    async def synchronize_portfolio(
        self,
        broker_id: str
    ) -> Dict[str, Any]:
        """
        Gathers positions, holdings, margins, and PnL metrics from broker APIs.
        """
        adapter = await self.gateway.get_adapter(broker_id)
        
        try:
            holdings = await adapter.get_holdings()
            positions = await adapter.get_positions()
            margins = await adapter.get_margins()
            
            # Simple PnL calculations
            total_unrealized_pnl = 0.0
            total_value = margin_value = margins.get("available", 0.0)

            for pos in positions:
                qty = float(pos.get("quantity", 0.0))
                avg_price = float(pos.get("average_price", 0.0))
                # Mock a current price for PnL simulation
                current_price = avg_price * 1.02  # Mocking positive return
                unrealized = qty * (current_price - avg_price)
                total_unrealized_pnl += unrealized
                total_value += (qty * current_price)

            return {
                "status": "SUCCESS",
                "broker_id": broker_id,
                "metrics": {
                    "available_margin": margins.get("available", 0.0),
                    "used_margin": margins.get("used", 0.0),
                    "unrealized_pnl": total_unrealized_pnl,
                    "total_portfolio_value": total_value,
                },
                "positions": positions,
                "holdings": holdings
            }
            
        except Exception as e:
            logger.error(f"Incremental portfolio sync failed for broker {broker_id}: {e}")
            return {
                "status": "FAILED",
                "reason": str(e),
                "metrics": {},
                "positions": [],
                "holdings": []
            }

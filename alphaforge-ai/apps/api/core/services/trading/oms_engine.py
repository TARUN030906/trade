import time
import logging
import uuid
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.execution_snapshot import ExecutionSnapshot
from core.services.risk.validator import PreTradeRiskValidator
from core.services.broker.gateway import BrokerGateway

logger = logging.getLogger("alphaforge-api.oms")

class OMSEngine:
    def __init__(self):
        self.gateway = BrokerGateway()

    async def submit_order(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        asset_id: str,
        qty: float,
        price: float,
        side: str,
        order_type: str,
        broker_id: str,
        account_id: str,
        strategy_id: Optional[uuid.UUID] = None,
        risk_rules: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Runs Pre-Trade Risk Checks -> Smart Order Router Selection -> Broker Adapter Submission -> Snapshot registration.
        """
        start_time = time.time()
        order_intent = {
            "symbol": asset_id,
            "quantity": qty,
            "price": price,
            "side": side,
            "type": order_type
        }

        # 1. Fetch current positions and margins to run pre-trade risk check
        adapter = await self.gateway.get_adapter(broker_id)
        
        try:
            account_summary = await adapter.get_margins()
            existing_positions = await adapter.get_positions()
        except Exception as e:
            logger.error(f"Failed to fetch account metrics from broker {broker_id}: {e}")
            account_summary = {"available": 0.0, "used": 0.0}
            existing_positions = []

        is_approved, risk_reason, risk_logs = PreTradeRiskValidator.validate_order(
            order_intent=order_intent,
            account_summary=account_summary,
            existing_positions=existing_positions,
            daily_cumulative_loss=0.0, # Pre-evaluate default
            settings=risk_rules
        )

        routing_decision = {
            "selected_broker": broker_id,
            "alternative_route": None,
            "latency_history_ms": [10, 20]
        }

        if not is_approved:
            # Register REJECTED snapshot in Db and return
            snapshot = ExecutionSnapshot(
                user_id=user_id,
                strategy_id=strategy_id,
                broker_id=broker_id,
                account_id=account_id,
                order_id=f"REJ-{str(uuid.uuid4())[:8]}",
                asset_id=asset_id,
                order_type=order_type,
                quantity=qty,
                price=price,
                risk_validation_result={"approved": False, "reason": risk_reason, "logs": risk_logs},
                routing_decision=routing_decision,
                execution_status="REJECTED",
                fill_details={},
                commission_fees=0.0,
                latency_ms=int((time.time() - start_time) * 1000),
                portfolio_impact={}
            )
            db.add(snapshot)
            await db.commit()
            return {
                "status": "REJECTED",
                "reason": risk_reason,
                "snapshot_id": str(snapshot.id)
            }

        # 2. Smart Order Routing (Split orders if iceberg, bracket or basket configuration applies)
        # For base execution, we submit to the selected adapter
        try:
            broker_result = await adapter.submit_order(order_intent)
            latency_ms = broker_result.get("latency_ms", int((time.time() - start_time) * 1000))
            
            # 3. Create success snapshot
            snapshot = ExecutionSnapshot(
                user_id=user_id,
                strategy_id=strategy_id,
                broker_id=broker_id,
                account_id=account_id,
                order_id=broker_result["order_id"],
                asset_id=asset_id,
                order_type=order_type,
                quantity=qty,
                price=price,
                risk_validation_result={"approved": True, "reason": "Approved", "logs": risk_logs},
                routing_decision=routing_decision,
                execution_status=broker_result["status"],
                fill_details={
                    "filled_quantity": broker_result["filled_qty"],
                    "average_price": broker_result["avg_price"]
                },
                commission_fees=broker_result["commission"],
                latency_ms=latency_ms,
                portfolio_impact={
                    "delta_cash": -order_value_delta(qty, price, side),
                    "delta_positions": qty if side.upper() == "BUY" else -qty
                }
            )
            db.add(snapshot)
            await db.commit()
            return {
                "status": "SUCCESS",
                "order_id": broker_result["order_id"],
                "snapshot_id": str(snapshot.id),
                "latency_ms": latency_ms
            }

        except Exception as ex:
            logger.error(f"Broker order submission failed for {broker_id}: {ex}")
            snapshot = ExecutionSnapshot(
                user_id=user_id,
                strategy_id=strategy_id,
                broker_id=broker_id,
                account_id=account_id,
                order_id=f"ERR-{str(uuid.uuid4())[:8]}",
                asset_id=asset_id,
                order_type=order_type,
                quantity=qty,
                price=price,
                risk_validation_result={"approved": True, "reason": "Approved", "logs": risk_logs},
                routing_decision=routing_decision,
                execution_status="FAILED",
                fill_details={"error": str(ex)},
                commission_fees=0.0,
                latency_ms=int((time.time() - start_time) * 1000),
                portfolio_impact={}
            )
            db.add(snapshot)
            await db.commit()
            return {
                "status": "FAILED",
                "reason": str(ex),
                "snapshot_id": str(snapshot.id)
            }

def order_value_delta(qty: float, price: float, side: str) -> float:
    val = float(qty) * float(price)
    return val if side.upper() == "BUY" else -val

import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.marketplace import Subscription, CopyTradingConfiguration, Strategy
from core.models.trading import Order, PaperAccount, Trade, Position
from core.services.strategy.risk_validation import RiskValidationService

class PortfolioReplicationEngine:
    """
    PortfolioReplicationEngine intercepts creator trades and replicates them to follower accounts,
    applying risk boundaries and position scaling.
    """

    @staticmethod
    async def replicate_trade(
        db: AsyncSession,
        strategy_id: uuid.UUID,
        creator_trade: Dict[str, Any]  # keys: symbol, side, qty, price, creator_capital
    ) -> List[Dict[str, Any]]:
        """
        Replicates a trade from creator to all active subscribers.
        Returns replication results summary for event logs.
        """
        symbol = creator_trade["symbol"]
        side = creator_trade["side"]
        creator_qty = float(creator_trade["qty"])
        price = float(creator_trade["price"])
        creator_capital = float(creator_trade.get("creator_capital", 100000.0))

        # Query all active subscriptions for this strategy
        stmt = select(Subscription).where(
            Subscription.strategy_id == strategy_id,
            Subscription.status == "ACTIVE"
        )
        res = await db.execute(stmt)
        subscriptions = res.scalars().all()

        replication_reports = []

        for sub in subscriptions:
            # Calculate Allocation scaling factor
            # allocation_ratio = Subscribed capital / Creator total capital
            allocated_capital = float(sub.capital_allocation)
            allocation_ratio = allocated_capital / creator_capital if creator_capital > 0 else 1.0

            # scale qty based on allocation ratio and risk scaling coefficient
            replicated_qty = creator_qty * allocation_ratio * sub.risk_scale

            # Avoid tiny, un-tradeable sizes
            if replicated_qty < 0.00001:
                replication_reports.append({
                    "subscription_id": str(sub.id),
                    "follower_id": str(sub.follower_id),
                    "status": "SKIPPED",
                    "reason": "Replicated quantity is too small to execute."
                })
                continue

            proposed_notional = replicated_qty * price

            # Retrieve follower current drawdown to pass to risk validator
            # If not explicitly tracked, we retrieve portfolio snaps or use 0
            current_drawdown_pct = 0.0 # default baseline

            # Execute validation
            is_valid, validation_error = await RiskValidationService.validate_copy_trade(
                db=db,
                subscription_id=sub.id,
                proposed_symbol=symbol,
                proposed_notional_value=proposed_notional,
                current_drawdown_pct=current_drawdown_pct
            )

            if not is_valid:
                replication_reports.append({
                    "subscription_id": str(sub.id),
                    "follower_id": str(sub.follower_id),
                    "status": "REJECTED",
                    "reason": validation_error
                })
                continue

            # Query paper account to place order
            acc_stmt = select(PaperAccount).where(PaperAccount.id == sub.follower_id)
            acc_res = await db.execute(acc_stmt)
            follower_account = acc_res.scalar_one_or_none()

            if not follower_account:
                replication_reports.append({
                    "subscription_id": str(sub.id),
                    "follower_id": str(sub.follower_id),
                    "status": "FAILED",
                    "reason": "Follower account not found."
                })
                continue

            # Check cash availability for buy orders
            if side == "BUY" and float(follower_account.balance) < proposed_notional:
                replication_reports.append({
                    "subscription_id": str(sub.id),
                    "follower_id": str(sub.follower_id),
                    "status": "FAILED",
                    "reason": f"Insufficient balance. Required: {proposed_notional}, Available: {follower_account.balance}"
                })
                continue

            # Place Order
            order_id = uuid.uuid4()
            new_order = Order(
                id=order_id,
                account_id=follower_account.id,
                symbol=symbol,
                side=side,
                type="MARKET",
                status="FILLED", # Auto-fill in this mock replication engine
                quantity=replicated_qty,
                price=price,
                filled_quantity=replicated_qty
            )
            db.add(new_order)

            # Record Trade
            trade_id = uuid.uuid4()
            new_trade = Trade(
                id=trade_id,
                account_id=follower_account.id,
                order_id=order_id,
                symbol=symbol,
                price=price,
                quantity=replicated_qty,
                commission=proposed_notional * 0.0005,  # 5 bps fee
                executed_at=datetime.now(timezone.utc)
            )
            db.add(new_trade)

            # Update Follower account balance
            cost_pnl = proposed_notional * (1 if side == "BUY" else -1)
            follower_account.balance = float(follower_account.balance) - cost_pnl - float(new_trade.commission)

            # Update Positions
            pos_stmt = select(Position).where(
                Position.account_id == follower_account.id,
                Position.symbol == symbol
            )
            pos_res = await db.execute(pos_stmt)
            pos = pos_res.scalar_one_or_none()

            if not pos:
                if side == "BUY":
                    pos = Position(
                        id=uuid.uuid4(),
                        account_id=follower_account.id,
                        symbol=symbol,
                        quantity=replicated_qty,
                        average_entry_price=price,
                        current_price=price
                    )
                    db.add(pos)
            else:
                if side == "BUY":
                    # recalculate avg entry
                    total_cost = (float(pos.quantity) * float(pos.average_entry_price)) + proposed_notional
                    pos.quantity = float(pos.quantity) + replicated_qty
                    if pos.quantity > 0:
                        pos.average_entry_price = total_cost / float(pos.quantity)
                else:
                    # sell
                    new_qty = float(pos.quantity) - replicated_qty
                    if new_qty <= 0:
                        await db.delete(pos)
                    else:
                        pos.quantity = new_qty

            await db.commit()

            replication_reports.append({
                "subscription_id": str(sub.id),
                "follower_id": str(sub.follower_id),
                "status": "SUCCESS",
                "order_id": str(order_id),
                "trade_id": str(trade_id),
                "replicated_qty": replicated_qty,
                "notional_value": proposed_notional
            })

        return replication_reports

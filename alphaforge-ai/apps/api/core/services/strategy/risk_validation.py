import uuid
from typing import Dict, Any, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.models.marketplace import CopyTradingConfiguration, Subscription
from core.models.trading import Position, PaperAccount

class RiskValidationService:
    """
    RiskValidationService enforces risk profiles, allocation thresholds,
    exposure caps and drawdown limits on incoming copy positions.
    """

    @staticmethod
    async def validate_copy_trade(
        db: AsyncSession,
        subscription_id: uuid.UUID,
        proposed_symbol: str,
        proposed_notional_value: float,
        current_drawdown_pct: float
    ) -> Tuple[bool, Optional[str]]:
        # Fetch Subscription and CopyTradingConfiguration
        stmt = select(Subscription).where(Subscription.id == subscription_id)
        res = await db.execute(stmt)
        subscription = res.scalar_one_or_none()
        if not subscription:
            return False, "Subscription not found."

        if subscription.status != "ACTIVE":
            return False, f"Subscription is not active (status: {subscription.status})."

        # Fetch CopyTradingConfiguration
        copy_stmt = select(CopyTradingConfiguration).where(CopyTradingConfiguration.subscription_id == subscription_id)
        copy_res = await db.execute(copy_stmt)
        config = copy_res.scalar_one_or_none()

        if not config:
            return False, "Copy trading configuration settings not found."

        # 1. Emergency Stop Check
        if config.emergency_stop:
            return False, "Risk Violation: Copy Trading halted due to Emergency Stop."

        # 2. Drawdown validation
        if current_drawdown_pct >= config.stop_copy_drawdown_pct:
            # Trigger Auto-Pause
            subscription.status = "PAUSED"
            await db.commit()
            return False, f"Risk Violation: Drawdown ({current_drawdown_pct:.2%}) exceeded drawdown limit ({config.stop_copy_drawdown_pct:.2%}). Replication paused."

        # 3. Maximum Allocation check
        if proposed_notional_value > float(config.max_allocation):
            return False, f"Risk Violation: Proposed trade size {proposed_notional_value} exceeds maximum allocation per copy order {config.max_allocation}."

        # 4. Exposure Limits checks (e.g. max position percentage in account)
        # Query follower account balance/equity
        acc_stmt = select(PaperAccount).where(PaperAccount.id == subscription.follower_id)
        acc_res = await db.execute(acc_stmt)
        account = acc_res.scalar_one_or_none()

        if account:
            account_balance = float(account.balance)
            if account_balance > 0:
                proposed_pct = proposed_notional_value / account_balance
                max_pos_pct = float(config.exposure_limits.get("max_position_pct", 0.30)) # default 30% exposure limit
                if proposed_pct > max_pos_pct:
                    return False, f"Risk Violation: Proposed trade exposure ({proposed_pct:.2%}) exceeds configuration limit ({max_pos_pct:.2%})."

        return True, None

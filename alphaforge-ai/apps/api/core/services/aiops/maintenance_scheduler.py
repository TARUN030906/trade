from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from core.models.aiops import AIOpsMaintenancePeriod

class MaintenanceScheduler:
    """Manages automation scheduling for service updates and system restarts."""

    @staticmethod
    async def schedule_maintenance(
        db: AsyncSession,
        description: str,
        target_service: str,
        base_time: Optional[datetime] = None
    ) -> AIOpsMaintenancePeriod:
        """Determines best low-traffic maintenance window and registers in schedules."""
        if not base_time:
            # Shift maintenance to low-traffic midnight slot next day
            now_utc = datetime.now(timezone.utc)
            base_time = datetime(
                year=now_utc.year,
                month=now_utc.month,
                day=now_utc.day,
                hour=2, # 2 AM low-traffic window default
                minute=0,
                second=0,
                tzinfo=timezone.utc
            ) + timedelta(days=1)

        period = AIOpsMaintenancePeriod(
            description=description,
            target_service=target_service,
            scheduled_time=base_time,
            duration_minutes={"duration": 60},
            health_checks=["check_service_port_alive", "check_db_queries_latency"]
        )

        db.add(period)
        await db.commit()
        await db.refresh(period)
        return period
